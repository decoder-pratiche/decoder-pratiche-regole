# Controlla regole.json e lo firma in regole-firmate.json. Gira da solo su GitHub quando cambia regole.json.
# La chiave privata sta nel segreto CHIAVE_REGOLE del repository: non va mai scritta in un file.
import base64, json, os, sys
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

PUBBLICA = 'MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEjVeIikUAExMBrHj1uHTON08R8HBW2yPQ6gb5c6nAHaSqaZIv0tytekrJUI/jcncWUIYMo8wZjHLtzqVZ8OrWpw=='
MASSIMO = 0.35  # variazione massima di un numero senza conferma

def ferma(m): sys.exit('FERMO: ' + m + ' Le app continuano a usare le regole di prima.')

def confronta(a, b, dove=''):
    """Stesse voci di prima e nessun salto strano: un errore di battitura non deve arrivare ai telefoni."""
    if isinstance(a, dict) and isinstance(b, dict):
        if manca := set(a) - set(b): ferma(f'in {dove or "valori"} mancano {sorted(manca)}.')
        for k in a: confronta(a[k], b[k], f'{dove}/{k}')
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) == len(b):
            for i, (x, y) in enumerate(zip(a, b)): confronta(x, y, f'{dove}/{i}')
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        if not isinstance(b, (int, float)) or isinstance(b, bool) or b < 0: ferma(f'{dove}: «{b}» non è un numero valido.')
        if a and abs(b - a) / a > MASSIMO: ferma(f'{dove} passa da {a} a {b}, più del {MASSIMO:.0%}. Se è giusto scrivi "conferma_salti": true in regole.json.')
    elif type(a) is not type(b): ferma(f'{dove}: tipo diverso da prima.')

def main():
    nuove = json.load(open('regole.json', encoding='utf-8'))
    salti = nuove.pop('conferma_salti', False)
    if nuove.get('app') != 'decoder-pratiche' or not isinstance(nuove.get('valori'), dict): ferma('regole.json non è completo.')
    vecchie = json.loads(json.load(open('regole-firmate.json', encoding='utf-8'))['dati'])
    if nuove == vecchie: return print('Nessun cambiamento da firmare.')
    if type(nuove.get('numero')) is not int or nuove['numero'] <= vecchie['numero']: ferma(f'"numero" deve essere più alto di {vecchie["numero"]}.')
    if type(nuove.get('anno')) is not int or not 2026 <= nuove['anno'] <= 2100: ferma('manca "anno": gli scaglioni IRPEF valgono solo per quell\'anno.')
    if not salti: confronta(vecchie['valori'], nuove['valori'])
    pem = os.environ.get('CHIAVE_REGOLE', '').strip()
    if not pem: ferma('manca il segreto CHIAVE_REGOLE.')
    try: k = serialization.load_pem_private_key(pem.encode(), None)
    except Exception: ferma('il segreto CHIAVE_REGOLE non è una chiave valida: va incollato tutto il testo del file .pem.')
    dati = json.dumps(nuove, ensure_ascii=False, separators=(',', ':'))
    der = k.sign(dati.encode(), ec.ECDSA(hashes.SHA256()))
    try: serialization.load_der_public_key(base64.b64decode(PUBBLICA)).verify(der, dati.encode(), ec.ECDSA(hashes.SHA256()))
    except Exception: ferma('la chiave non è quella che l\'app riconosce.')
    r, s = decode_dss_signature(der)
    firma = base64.b64encode(r.to_bytes(32, 'big') + s.to_bytes(32, 'big')).decode()
    with open('regole-firmate.json', 'w', encoding='utf-8') as f:
        json.dump({'app': 'decoder-pratiche', 'formato': 'firmato-1', 'dati': dati, 'firma': firma}, f, ensure_ascii=False, indent=1)
    print('Firmate le regole n.', nuove['numero'])

main()
