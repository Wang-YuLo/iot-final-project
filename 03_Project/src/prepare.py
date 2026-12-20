"""Install pinned camera decoder and generate lab-only Mosquitto profiles."""
from datetime import datetime,timedelta,timezone
import hashlib, ipaddress, os, urllib.request
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization as ser
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID as EKU
from gateway import HOME

def provision():
    HOME.mkdir(mode=0o700,parents=True,exist_ok=True)
    if not (HOME/"ca.crt").exists():
        now=datetime.now(timezone.utc)
        def name(n):return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,n)])
        def build(key,n):
            return (x509.CertificateBuilder().subject_name(name(n)).issuer_name(name("B01 Lab CA"))
                    .public_key(key.public_key()).serial_number(x509.random_serial_number())
                    .not_valid_before(now-timedelta(minutes=5)).not_valid_after(now+timedelta(days=90)))
        def keygen():return rsa.generate_private_key(public_exponent=65537,key_size=2048)
        ca=keygen()
        root=build(ca,"B01 Lab CA").add_extension(x509.BasicConstraints(ca=True,path_length=0),True).sign(ca,hashes.SHA256())
        for n in ("broker","bridge","server"):
            key=keygen()
            cert=build(key,n).add_extension(x509.BasicConstraints(ca=False,path_length=None),True)
            if n=="broker":
                cert=cert.add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]),False)
            cert=cert.add_extension(x509.ExtendedKeyUsage([EKU.SERVER_AUTH if n=="broker" else EKU.CLIENT_AUTH]),False)
            (HOME/(n+".crt")).write_bytes(cert.sign(ca,hashes.SHA256()).public_bytes(ser.Encoding.PEM))
            path=HOME/(n+".key")
            path.write_bytes(key.private_bytes(ser.Encoding.PEM,ser.PrivateFormat.PKCS8,ser.NoEncryption()))
            path.chmod(0o600)
        (HOME/"ca.crt").write_bytes(root.public_bytes(ser.Encoding.PEM))
    (HOME/"plain.conf").write_text("listener 1883 127.0.0.1\nallow_anonymous true\n")
    (HOME/"acl").write_text("""user bridge
topic read bell/B01/cmd
topic read bell/B01/ring
topic write bell/B01/state
topic write bell/B01/ack
user server
topic write bell/B01/cmd
topic write bell/B01/ring
topic read bell/B01/state
topic read bell/B01/ack
""")
    (HOME/"tls.conf").write_text(f"""listener 8883 127.0.0.1
cafile {HOME}/ca.crt
certfile {HOME}/broker.crt
keyfile {HOME}/broker.key
require_certificate true
use_identity_as_username true
allow_anonymous false
acl_file {HOME}/acl
""")
    dest=HOME/"jsQR.js"
    body=dest.read_bytes() if dest.exists() else urllib.request.urlopen(
        "https://cdn.jsdelivr.net/npm/jsqr@1.4.0/dist/jsQR.js",timeout=45).read()
    if hashlib.sha256(body).hexdigest()!="bc40c8a15196236b2314db0856f72ca0b49980cd5413b8c852a7349f5fee0859":
        raise ValueError("jsQR checksum mismatch")
    dest.write_bytes(body)
    print("OK",HOME)
if __name__=="__main__":
    os.umask(0o077)
    provision()
