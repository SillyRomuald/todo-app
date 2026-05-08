# Todo App — Universiteto projektas

## Paleidimas

### 1. Įdiegti priklausomybes
```bash
pip install flask flask-cors pyjwt
```

### 2. Paleisti serverį
```bash
python app.py
```

### 3. Atidaryti naršyklėje
```
http://localhost:5000
```

> Pastaba: `templates/index.html` Flask automatiškai aptarnauja per `/` maršrutą.
> Kad tai veiktų, reikia pridėti vieną eilutę į `app.py` (žr. žemiau).

---

## Prisijungimo duomenys (testavimui)
- Vartotojas: `admin`
- Slaptažodis: `admin123`

---

## API santrauka

| Metodas | URL                  | Veiksmas         | Auth |
|---------|----------------------|------------------|------|
| POST    | /api/login           | Gauti token'ą    | Ne   |
| GET     | /api/todos           | Visi todos       | Taip |
| GET     | /api/todos?done=true | Filtruoti        | Taip |
| GET     | /api/todos/<id>      | Vienas todo      | Taip |
| POST    | /api/todos           | Sukurti          | Taip |
| PUT     | /api/todos/<id>      | Pakeisti         | Taip |
| DELETE  | /api/todos/<id>      | Ištrinti         | Taip |

---

## Projekto struktūra
```
todo-app/
├── app.py              ← Flask backend
├── templates/
│   └── index.html      ← Frontend (HTML + CSS + JS)
└── README.md
```

---

## Reikalavimai (patikrinimas)
- ✅ 5+ API endpoint'ai
- ✅ POST, PUT, DELETE HTTP metodai
- ✅ Path parametras: /todos/<id>
- ✅ Query parametras: ?done=true/false
- ✅ Header parametras: Authorization: Bearer <token>
- ✅ JWT autorizacija
- ✅ Užklausų validavimas
- ✅ Responsive design (PC / planšetė / telefonas)
- ✅ Duomenys saugomi RAM
