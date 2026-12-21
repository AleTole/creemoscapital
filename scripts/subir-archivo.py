"""
Sube a Hostinger SOLO los archivos que se indiquen (por FTPS), sin tocar el resto del sitio.
Antes de reemplazar, guarda una copia del archivo que había en el servidor en respaldo-ftp/.
Uso (desde la carpeta creemoscapital):
    python scripts/subir-archivo.py src/index.html
La contraseña de FTP se pide al correr y no se muestra ni se guarda (o se lee de la variable FTP_PASS).
"""
import ftplib, getpass, os, ssl, sys, datetime

FTP_HOST = "46.202.196.109"
FTP_USER = "u865832091.creemoscapital.com"

archivos = sys.argv[1:]
if not archivos:
    sys.exit("Indica qué subir, por ejemplo: python scripts/subir-archivo.py src/index.html")
for a in archivos:
    if not a.replace("\\", "/").startswith("src/") or not os.path.isfile(a):
        sys.exit(f"{a}: tiene que ser un archivo dentro de src/")

clave = os.environ.get("FTP_PASS") or getpass.getpass("Contraseña de FTP de Hostinger (no se muestra): ")
ftp = ftplib.FTP_TLS(context=ssl._create_unverified_context())
ftp.connect(FTP_HOST, 21, timeout=30)
ftp.login(FTP_USER, clave)
ftp.prot_p()
sello = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
os.makedirs("respaldo-ftp", exist_ok=True)
for a in archivos:
    remoto = a.replace("\\", "/")[len("src/"):]          # el login ya deja en public_html
    copia = os.path.join("respaldo-ftp", f"{sello}-{remoto.replace('/', '_')}")
    try:
        with open(copia, "wb") as f:
            ftp.retrbinary(f"RETR {remoto}", f.write)
        print(f"Copia del servidor guardada en {copia}")
    except ftplib.error_perm:
        os.remove(copia)
        print(f"{remoto} no existía en el servidor (se sube nuevo)")
    with open(a, "rb") as f:
        ftp.storbinary(f"STOR {remoto}", f)
    print(f"Subido {a} -> https://creemoscapital.com/{remoto}")
ftp.quit()
print("Listo. Abre la página con Ctrl + F5.")
