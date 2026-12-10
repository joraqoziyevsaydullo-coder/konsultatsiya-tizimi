"""2-topshiriq: SQL-in'eksiya zaifligi (zaif va xavfsiz versiya)."""
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE yozuvlar(id INTEGER, talaba TEXT, oqituvchi TEXT)")
db.execute("INSERT INTO yozuvlar VALUES(1,'ali','Karimov')")
db.execute("INSERT INTO yozuvlar VALUES(2,'vali','Karimov')")


def yozuvlarim_zaif(talaba):
    sql = f"SELECT * FROM yozuvlar WHERE talaba='{talaba}'"
    return db.execute(sql).fetchall()


def yozuvlarim_xavfsiz(talaba):
    return db.execute("SELECT * FROM yozuvlar WHERE talaba=?", (talaba,)).fetchall()


hujum = "' OR '1'='1"
print("Zaif versiya:   ", yozuvlarim_zaif(hujum))
print("Xavfsiz versiya:", yozuvlarim_xavfsiz(hujum))
