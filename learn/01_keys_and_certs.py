"""
金鑰與憑證：用跑的來理解
執行：python learn/01_keys_and_certs.py

故事：工廠做了一台感測器，主人要確認「跟我說話的真的是這台感測器」。
"""
import os
import sys
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.exceptions import InvalidSignature

sys.stdout.reconfigure(encoding="utf-8")


def pub_bytes(public_key):
    """把公鑰轉成 bytes（才能放進憑證、印出來）"""
    return public_key.public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint
    )


def sign(private_key, data: bytes) -> bytes:
    return private_key.sign(data, ec.ECDSA(hashes.SHA256()))


def verify(public_key, signature: bytes, data: bytes) -> bool:
    try:
        public_key.verify(signature, data, ec.ECDSA(hashes.SHA256()))
        return True
    except InvalidSignature:
        return False


def step(title):
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


# ------------------------------------------------------------
step("第 1 步：裝置產生一對金鑰（私鑰＋公鑰）")
# ------------------------------------------------------------
device_private = ec.generate_private_key(ec.SECP256R1())  # 私鑰：只存在裝置裡
device_public = device_private.public_key()               # 公鑰：可以給任何人
print("私鑰：一個很大的秘密數字，永遠不離開裝置（這裡不印出來）")
print("公鑰（前 16 bytes）：", pub_bytes(device_public)[:16].hex(), "...")
print("→ 公鑰是從私鑰算出來的；但從公鑰『算不回』私鑰。")

# ------------------------------------------------------------
step("第 2 步：簽名＝用私鑰對一段資料算出一個『只有私鑰算得出來』的值")
# ------------------------------------------------------------
message = b"temperature=25.3"
signature = sign(device_private, message)
print("資料：", message)
print("簽名（前 16 bytes）：", signature[:16].hex(), "...")
print("用公鑰驗證『原本的資料』：", verify(device_public, signature, message))

tampered = b"temperature=99.9"
print("有人把資料改成", tampered, "→ 驗證：", verify(device_public, signature, tampered))
print("→ 資料改一個字，簽名就對不上。這就是『防竄改』。")

# ------------------------------------------------------------
step("第 3 步：冒充者沒有私鑰，簽不出能通過驗證的簽名")
# ------------------------------------------------------------
attacker_private = ec.generate_private_key(ec.SECP256R1())
fake_signature = sign(attacker_private, message)
print("冒充者用『自己的』私鑰簽同一段資料，拿裝置的公鑰驗證：",
      verify(device_public, fake_signature, message))
print("→ 只有真正的裝置簽得出來。這就是『證明身分』。")

# ------------------------------------------------------------
step("第 4 步：問題來了——主人怎麼知道『這個公鑰』真的是那台裝置的？")
# ------------------------------------------------------------
print("冒充者也可以拿自己的公鑰說「這是感測器的公鑰喔」。")
print("解法：找一個大家都相信的單位（這裡是工廠）背書 → 這就是『憑證』。")

factory_private = ec.generate_private_key(ec.SECP256R1())  # 工廠的私鑰：只在工廠
factory_public = factory_private.public_key()               # 工廠的公鑰：主人事先就有

# 憑證 = 「這個公鑰屬於 GUID=abc123 的裝置」＋ 工廠對這句話的簽名
cert_content = b"GUID=abc123|PUBKEY=" + pub_bytes(device_public)
certificate = {"content": cert_content, "factory_signature": sign(factory_private, cert_content)}
print("憑證內容：GUID=abc123 ＋ 裝置公鑰")
print("工廠在憑證上簽名 → 憑證做好了，寫進裝置（憑證是公開的，不怕被看）")

# ------------------------------------------------------------
step("第 5 步：實際報到——主人只事先知道『工廠的公鑰』")
# ------------------------------------------------------------
nonce = os.urandom(16)  # 主人出一個隨機題目，防止有人重播舊的回答
print("主人：請證明你是 GUID=abc123，題目（亂數）是", nonce.hex()[:16], "...")

# 裝置回答：憑證＋對題目的簽名
answer = sign(device_private, nonce)

ok_cert = verify(factory_public, certificate["factory_signature"], certificate["content"])
print("主人檢查①：憑證上真的有工廠的簽名嗎？", ok_cert)

device_pub_from_cert = ec.EllipticCurvePublicKey.from_encoded_point(
    ec.SECP256R1(), certificate["content"].split(b"PUBKEY=")[1]
)
ok_answer = verify(device_pub_from_cert, answer, nonce)
print("主人檢查②：用憑證裡的公鑰，驗證裝置對題目的簽名：", ok_answer)
print("→ 兩個都通過 = 確定是工廠做的、GUID=abc123 的那台裝置。")

# ------------------------------------------------------------
step("第 6 步：三種攻擊，全部失敗")
# ------------------------------------------------------------
# 攻擊 A：偷看到憑證（公開的），但沒有裝置私鑰
fake_answer = sign(attacker_private, nonce)
print("A. 冒充者拿著偷來的憑證，但用自己的私鑰回答：",
      verify(device_pub_from_cert, fake_answer, nonce))

# 攻擊 B：自己做一張憑證，放自己的公鑰
fake_content = b"GUID=abc123|PUBKEY=" + pub_bytes(attacker_private.public_key())
fake_cert_sig = sign(attacker_private, fake_content)  # 沒有工廠私鑰，只能自己簽
print("B. 冒充者自己做憑證（沒有工廠的簽名）：",
      verify(factory_public, fake_cert_sig, fake_content))

# 攻擊 C：錄下上一次的正確回答，下一次重播
new_nonce = os.urandom(16)
print("C. 錄下舊的回答，拿來回答新的題目（重放攻擊）：",
      verify(device_pub_from_cert, answer, new_nonce))

print("""
總結：
  私鑰 ＝ 只有你會寫的筆跡（簽名用，絕不外流）
  公鑰 ＝ 你的筆跡樣本（別人拿來比對簽名，可以公開）
  憑證 ＝ 公證人（工廠／CA）簽名保證「這份筆跡樣本屬於某某人」
  亂數 ＝ 每次出不同的題目，錄下舊答案也沒用

FDO 的所有權憑證是同一個概念，只是變成一串：工廠簽給經銷商、經銷商簽給買家……
""")
