import math, os, sqlite3, time

DB_PATH = os.environ.get("DB_PATH", "alarmlar.db")
ESIK = 90.0          # °C, alarm eşiği
ARIZA_SURESI = 60    # sn, sonra motor normale döner

def baglan():
    db = sqlite3.connect(DB_PATH, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS alarmlar (
        id INTEGER PRIMARY KEY, arac_id INTEGER NOT NULL,
        ariza_zamani REAL NOT NULL, alarm_zamani REAL, sicaklik REAL)""")
    return db

def konum(arac_id, t):                    # 0-100 arası harita koordinatı
    aci = 2 * math.pi * (t / (60 + 5 * arac_id) + arac_id / 10)
    return (50 + (15 + 3 * arac_id) * math.cos(aci),
            50 + (10 + 3 * arac_id) * math.sin(aci))

def sicaklik(arac_id, t, ariza_zamani=None):
    normal = 65 + 5 * math.sin(t / 10 + arac_id)
    if ariza_zamani is None or t - ariza_zamani > ARIZA_SURESI:
        return normal
    return min(normal + 3 * (t - ariza_zamani), 120)

def alarm_yaz(db, kayit_id, t, derece):     # iki işçi aynı anda çağırsa da tek kez yazar
    with db:
        return db.execute("UPDATE alarmlar SET alarm_zamani=?, sicaklik=? "
                          "WHERE id=? AND alarm_zamani IS NULL",
                          (t, derece, kayit_id)).rowcount == 1
