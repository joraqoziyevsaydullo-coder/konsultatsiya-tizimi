"""Konsultatsiyaga yozilish tizimi (konsol versiyasi)."""
import sqlite3
from datetime import datetime, timedelta

import bcrypt

MAX_URINISH = 5          # XT-02: 5 marta xato kirishda bloklash
BLOK_DAQIQA = 15
ISH_BOSHI, ISH_OXIRI = 9, 17   # konsultatsiya vaqti 09:00-17:00
FORMAT = "%Y-%m-%d %H:%M"


def ulanish(yol="konsultatsiya.db"):
    conn = sqlite3.connect(yol)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users("
        "login TEXT PRIMARY KEY, parol_xesh BLOB, rol TEXT, "
        "urinish INTEGER DEFAULT 0, blok_gacha TEXT)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS yozuvlar("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, talaba TEXT, "
        "oqituvchi TEXT, vaqt TEXT)"
    )
    return conn


def parol_tekshir(p):
    """Parol qoidalari: 8-20 belgi, kamida bitta raqam."""
    if len(p) < 8 or len(p) > 20:
        return "Uzunlik 8-20 belgi bo'lishi kerak"
    if not any(c.isdigit() for c in p):
        return "Kamida bitta raqam bo'lishi kerak"
    return "OK"


def vaqt_tekshir(matn, hozir=None):
    """Vaqt formati, ish soatlari va kelajakda ekanini tekshiradi."""
    hozir = hozir or datetime.now()
    try:
        v = datetime.strptime(matn, FORMAT)
    except ValueError:
        return "Format noto'g'ri (YYYY-OO-KK SS:DD)"
    if v <= hozir:
        return "Vaqt kelajakda bo'lishi kerak"
    if v.hour < ISH_BOSHI or v.hour >= ISH_OXIRI or v.minute not in (0, 30):
        return "Vaqt 09:00-17:00 oralig'ida, 30 daqiqalik qadamda bo'lsin"
    return "OK"


def royxatdan_otish(conn, login, parol, rol="talaba"):
    natija = parol_tekshir(parol)
    if natija != "OK":
        return natija
    xesh = bcrypt.hashpw(parol.encode(), bcrypt.gensalt())
    try:
        conn.execute("INSERT INTO users(login, parol_xesh, rol) VALUES(?,?,?)",
                     (login, xesh, rol))
    except sqlite3.IntegrityError:
        return "Bu login band"
    conn.commit()
    return "OK"


def kirish(conn, login, parol, hozir=None):
    hozir = hozir or datetime.now()
    q = conn.execute("SELECT parol_xesh, urinish, blok_gacha FROM users "
                     "WHERE login=?", (login,)).fetchone()
    if q is None:
        return False
    xesh, urinish, blok = q
    if blok and datetime.strptime(blok, FORMAT) > hozir:
        return False
    if bcrypt.checkpw(parol.encode(), xesh):
        conn.execute("UPDATE users SET urinish=0, blok_gacha=NULL WHERE login=?",
                     (login,))
        conn.commit()
        return True
    urinish += 1
    blok_vaqt = None
    if urinish >= MAX_URINISH:
        blok_vaqt = (hozir + timedelta(minutes=BLOK_DAQIQA)).strftime(FORMAT)
        urinish = 0
    conn.execute("UPDATE users SET urinish=?, blok_gacha=? WHERE login=?",
                 (urinish, blok_vaqt, login))
    conn.commit()
    return False


def yozilish(conn, talaba, oqituvchi, vaqt, hozir=None):
    natija = vaqt_tekshir(vaqt, hozir)
    if natija != "OK":
        return natija
    band = conn.execute("SELECT 1 FROM yozuvlar WHERE oqituvchi=? AND vaqt=?",
                        (oqituvchi, vaqt)).fetchone()
    if band:
        return "Bu vaqt band"
    conn.execute("INSERT INTO yozuvlar(talaba, oqituvchi, vaqt) VALUES(?,?,?)",
                 (talaba, oqituvchi, vaqt))
    conn.commit()
    return "OK"


def bekor_qilish(conn, talaba, yozuv_id):
    """Talaba faqat o'z yozuvini bekor qila oladi."""
    c = conn.execute("DELETE FROM yozuvlar WHERE id=? AND talaba=?",
                     (yozuv_id, talaba))
    conn.commit()
    return c.rowcount == 1


def yozuvlarim(conn, talaba):
    return conn.execute("SELECT id, oqituvchi, vaqt FROM yozuvlar "
                        "WHERE talaba=? ORDER BY vaqt", (talaba,)).fetchall()


def menyu():
    conn = ulanish()
    print("1-Ro'yxatdan o'tish  2-Kirish  0-Chiqish")
    while True:
        tanlov = input("> ").strip()
        if tanlov == "0":
            break
        login = input("Login: ")
        parol = input("Parol: ")
        if tanlov == "1":
            print(royxatdan_otish(conn, login, parol))
        elif tanlov == "2" and kirish(conn, login, parol):
            print("Xush kelibsiz!")
            o = input("O'qituvchi: ")
            v = input("Vaqt (YYYY-OO-KK SS:DD): ")
            print(yozilish(conn, login, o, v))
            print(yozuvlarim(conn, login))
        elif tanlov == "2":
            print("Login yoki parol xato (yoki hisob bloklangan)")


if __name__ == "__main__":
    menyu()
