import sqlite3
import os
from tabulate import tabulate


class UniversitySystem:
    def __init__(self, db_name="University.db"):
        # Eski faylni o‘chirish
        if os.path.exists(db_name):
            os.remove(db_name)

        self.conn = sqlite3.connect(db_name)
        self.cur = self.conn.cursor()

        # Dars vaqtlari
        self.times = ["08:00-09:20", "09:30-10:50", "11:00-12:20"]

        self.create_tables()
        self.seed_data()

    def create_tables(self):
        self.cur.execute("""CREATE TABLE student (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            surname TEXT,
            login TEXT,
            password TEXT
        )""")

        self.cur.execute("""CREATE TABLE teacher (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            surname TEXT,
            login TEXT,
            password TEXT
        )""")

        self.cur.execute("""CREATE TABLE subject (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            teacher_id INTEGER,
            FOREIGN KEY (teacher_id) REFERENCES teacher(id)
        )""")

        self.cur.execute("""CREATE TABLE schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER,
            day TEXT,
            hour TEXT,
            FOREIGN KEY (subject_id) REFERENCES subject(id)
        )""")

        self.cur.execute("""CREATE TABLE attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject_id INTEGER,
            day TEXT,
            status INTEGER
        )""")

        self.cur.execute("""CREATE TABLE student_subject (
            student_id INTEGER,
            subject_id INTEGER,
            FOREIGN KEY (student_id) REFERENCES student(id),
            FOREIGN KEY (subject_id) REFERENCES subject(id)
        )""")

        self.conn.commit()

    def seed_data(self):
        students = [
            ("Ali", "Aliyev", "1111", "1111"),
            ("Vali", "Valiyev", "2222", "2222"),
            ("Hasan", "Husanov", "3333", "3333"),
            ("Olim", "Karimov", "4444", "4444"),
            ("Bobur", "Sobirov", "5555", "5555"),
        ]
        teachers = [
            ("Aziz", "Azizov", "12345", "12345"),
            ("Dilshod", "Qodirov", "54321", "54321"),
        ]

        self.cur.executemany("INSERT INTO student(name,surname,login,password) VALUES(?,?,?,?)", students)
        self.cur.executemany("INSERT INTO teacher(name,surname,login,password) VALUES(?,?,?,?)", teachers)
        self.conn.commit()

        subjects = [
            ("Matematika", 1),
            ("Fizika", 1),
            ("Informatika", 2),
            ("Ingliz tili", 2),
            ("Ona tili", 1),
            ("Tarix", 2),
            ("Kimyo", 1),
        ]

        self.cur.executemany("INSERT INTO subject(name, teacher_id) VALUES(?,?)", subjects)
        self.conn.commit()

        student_subjects = [
            (1, 1), (1, 2), (1, 3),
            (2, 1), (2, 4), (2, 5),
            (3, 2), (3, 6), (3, 7),
            (4, 3), (4, 4), (4, 7),
            (5, 1), (5, 5), (5, 6),
        ]
        self.cur.executemany("INSERT INTO student_subject(student_id, subject_id) VALUES(?,?)", student_subjects)
        self.conn.commit()

        jadval = {
            "Dushanba": ["Matematika", "Fizika", "Informatika"],
            "Seshanba": ["Ingliz tili", "Ona tili"],
            "Chorshanba": ["Tarix", "Kimyo", "Matematika"],
            "Payshanba": ["Fizika", "Informatika"],
            "Juma": ["Ingliz tili", "Ona tili", "Tarix"]
        }

        for day, fanlar in jadval.items():
            for i, fan in enumerate(fanlar):
                self.cur.execute("SELECT id FROM subject WHERE name=?", (fan,))
                subj_id = self.cur.fetchone()[0]
                self.cur.execute("INSERT INTO schedule(subject_id, day, hour) VALUES(?,?,?)",
                                 (subj_id, day, self.times[i]))

        self.conn.commit()

    # === LOGIN ===
    def login(self):
        lg = input("Loginni kiriting: ")
        pw = input("Parolni kiriting: ")

        self.cur.execute("SELECT * FROM student WHERE login=? AND password=?", (lg, pw))
        st = self.cur.fetchone()
        if st:
            self.student_menu(st)
            return

        self.cur.execute("SELECT * FROM teacher WHERE login=? AND password=?", (lg, pw))
        tch = self.cur.fetchone()
        if tch:
            self.teacher_menu(tch)
            return

        print("Login yoki parol xato!")
        self.login()

    # === STUDENT MENU ===
    def student_menu(self, st):
        while True:
            print(f"\nXush kelibsiz, {st[1]} {st[2]}!")
            print("1. Dars jadvali")
            print("2. Davomat")
            print("3. Ma'lumotlarni tahrirlash")
            print("4. Chiqish")
            c = input("Tanlang: ")

            if c == "1":
                self.show_student_schedule(st)
            elif c == "2":
                self.show_attendance(st)
            elif c == "3":
                st = self.edit_student(st)
            elif c == "4":
                self.login()
            else:
                print("Noto‘g‘ri tanlov!")

    # === TEACHER MENU ===
    def teacher_menu(self, tch):
        while True:
            print(f"\nXush kelibsiz, o‘qituvchi {tch[1]} {tch[2]}!")
            print("1. Dars jadvalim")
            print("2. Davomat qo‘yish")
            print("3. Ma'lumotlarni tahrirlash")
            print("4. Chiqish")
            c = input("Tanlang: ")

            if c == "1":
                self.show_teacher_schedule(tch)
            elif c == "2":
                self.set_attendance(tch)
            elif c == "3":
                tch = self.edit_teacher(tch)
            elif c == "4":
                self.login()
            else:
                print("Noto‘g‘ri tanlov!")

    # === Jadval chiqarish ===
    def show_student_schedule(self, st):
        self.cur.execute("SELECT subject_id FROM student_subject WHERE student_id=?", (st[0],))
        student_fanlar = [row[0] for row in self.cur.fetchall()]

        kunlar = ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma"]
        jadval = {vaqt: {kun: "" for kun in kunlar} for vaqt in self.times}

        self.cur.execute("""SELECT schedule.day, schedule.hour, subject.name, subject.id 
                           FROM schedule 
                           JOIN subject ON schedule.subject_id=subject.id""")
        rows = self.cur.fetchall()

        for d, h, f, fid in rows:
            if fid in student_fanlar:
                jadval[h][d] = f

        table = []
        for vaqt in self.times:
            row = [vaqt] + [jadval[vaqt][kun] for kun in kunlar]
            table.append(row)

        headers = ["Vaqt"] + kunlar
        print("\n📚 Sizning dars jadvalingiz:\n")
        print(tabulate(table, headers=headers, tablefmt="grid"))

    def show_teacher_schedule(self, tch):
        self.cur.execute("SELECT id FROM subject WHERE teacher_id=?", (tch[0],))
        teacher_fanlar = [row[0] for row in self.cur.fetchall()]

        kunlar = ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma"]
        jadval = {vaqt: {kun: "" for kun in kunlar} for vaqt in self.times}

        self.cur.execute("""SELECT schedule.day, schedule.hour, subject.name, subject.id 
                           FROM schedule 
                           JOIN subject ON schedule.subject_id=subject.id""")
        rows = self.cur.fetchall()

        for d, h, f, fid in rows:
            if fid in teacher_fanlar:
                jadval[h][d] = f

        table = []
        for vaqt in self.times:
            row = [vaqt] + [jadval[vaqt][kun] for kun in kunlar]
            table.append(row)

        headers = ["Vaqt"] + kunlar
        print("\n📚 Sizning dars jadvalingiz:\n")
        print(tabulate(table, headers=headers, tablefmt="grid"))

    # === Attendance ===
    def show_attendance(self, st):
        self.cur.execute("SELECT day, subject_id, status FROM attendance WHERE student_id=?", (st[0],))
        for row in self.cur.fetchall():
            self.cur.execute("SELECT name FROM subject WHERE id=?", (row[1],))
            fan = self.cur.fetchone()[0]
            holat = "Bor" if row[2] == 1 else "Yo‘q"
            print(f"{row[0]} | {fan} | {holat}")

    def set_attendance(self, tch):
        self.show_teacher_schedule(tch)
        print("\nDavomat qo‘yish uchun: D=Dushanba, S=Seshanba, Ch=Chorshanba, P=Payshanba, J=Juma")

        while True:
            tanla = input("Masalan: D3 (Dushanba 3-para), ortga qaytish uchun 0: ").strip()

            if tanla == "0":
                break

            day_map = {"D": "Dushanba", "S": "Seshanba", "Ch": "Chorshanba", "P": "Payshanba", "J": "Juma"}
            kun_kod = "".join([c for c in tanla if not c.isdigit()])
            para = "".join([c for c in tanla if c.isdigit()])

            if kun_kod not in day_map or not para.isdigit():
                print("❌ Xato format! Qayta kiriting.")
                continue

            day = day_map[kun_kod]
            index = int(para) - 1
            if index >= len(self.times):
                print("❌ Bunday para yo‘q! Qayta kiriting.")
                continue

            hour = self.times[index]

            self.cur.execute("""SELECT subject.id, subject.name 
                               FROM schedule 
                               JOIN subject ON subject.id=schedule.subject_id
                               WHERE schedule.day=? AND schedule.hour=? AND subject.teacher_id=?""",
                             (day, hour, tch[0]))
            subj = self.cur.fetchone()
            if not subj:
                print("❌ Bu vaqtda sizda dars yo‘q! Qayta kiriting.")
                continue

            subj_id, subj_name = subj
            print(f"\n{day} | {hour} | {subj_name}\n")

            self.cur.execute("""SELECT student.id, student.name, student.surname 
                               FROM student_subject 
                               JOIN student ON student.id=student_subject.student_id
                               WHERE student_subject.subject_id=?""", (subj_id,))
            st_list = self.cur.fetchall()

            for s in st_list:
                print(f"{s[0]} - {s[1]} {s[2]}")

            dav = input("Davomat kiriting (masalan 11100...): ")
            for i, s in enumerate(st_list):
                status = int(dav[i]) if i < len(dav) else 0
                self.cur.execute("INSERT INTO attendance(student_id,subject_id,day,status) VALUES(?,?,?,?)",
                                 (s[0], subj_id, day, status))
            self.conn.commit()
            print("✅ Davomat saqlandi!\n")
            break

    # === Edit info ===
    def edit_student(self, st):
        print("\n📝 Ma'lumotlarni tahrirlash:")
        yangi_ism = input(f"Ism ({st[1]}): ") or st[1]
        yangi_fam = input(f"Familiya ({st[2]}): ") or st[2]
        yangi_login = input(f"Login ({st[3]}): ") or st[3]
        yangi_parol = input(f"Parol ({st[4]}): ") or st[4]

        self.cur.execute("""UPDATE student SET name=?, surname=?, login=?, password=? WHERE id=?""",
                         (yangi_ism, yangi_fam, yangi_login, yangi_parol, st[0]))
        self.conn.commit()

        self.cur.execute("SELECT * FROM student WHERE id=?", (st[0],))
        return self.cur.fetchone()

    def edit_teacher(self, tch):
        print("\n📝 Ma'lumotlarni tahrirlash:")
        yangi_ism = input(f"Ism ({tch[1]}): ") or tch[1]
        yangi_fam = input(f"Familiya ({tch[2]}): ") or tch[2]
        yangi_login = input(f"Login ({tch[3]}): ") or tch[3]
        yangi_parol = input(f"Parol ({tch[4]}): ") or tch[4]

        self.cur.execute("""UPDATE teacher SET name=?, surname=?, login=?, password=? WHERE id=?""",
                         (yangi_ism, yangi_fam, yangi_login, yangi_parol, tch[0]))
        self.conn.commit()

        self.cur.execute("SELECT * FROM teacher WHERE id=?", (tch[0],))
        return self.cur.fetchone()


# === START ===
if __name__ == "__main__":
    system = UniversitySystem()
    system.login()
