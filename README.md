# 📝 Notes App – Flask + Docker + MySQL

## 📌 Overview
Notes App is a simple web application for taking notes, built with **Flask** and running inside **Docker containers**.  
It supports integration with a MySQL database and can be easily deployed on **AWS EC2** or any Linux server.  

---

## ⚙️ Features
- Add and list notes via REST API.
- Health Check endpoint to verify application readiness.
- Runs with **Gunicorn** as a production server.
- Fully containerized using **Docker**.
- Can be connected to **MySQL** or **MariaDB**.

---

## 📂 Project Structure
```
notes-app/
│── app.py                # Flask app entry point
│── Dockerfile            # Docker image definition
│── docker-compose.yml    # Multi-container setup
│── requirements.txt      # Python dependencies
│── __pycache__/          # Compiled files
│── LICENSE               # MIT License for project usage and distribution
└── README.md             # Project Documentation
```
## 🖼 Structure Diagram
![Structure Diagram](images/structure-diagram.png "Structure Diagram")

---

## 🚀 Installation & Setup

### 1. Update system and install Docker
```bash
sudo yum update -y
sudo yum upgrade -y
sudo yum install docker -y
sudo systemctl start docker
sudo systemctl enable docker
docker --version
```

### 2. Install Docker Compose
```bash
DOCKER_COMPOSE_VERSION=$(curl -s https://api.github.com/repos/docker/compose/releases/latest | grep tag_name | cut -d '"' -f 4)
sudo curl -L "https://github.com/docker/compose/releases/download/${DOCKER_COMPOSE_VERSION}/docker-compose-linux-x86_64" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
docker-compose --version
```

### 3. (Optional) Install Python + Gunicorn locally
```bash
sudo dnf install python3-pip -y
pip3 install flask gunicorn mysql-connector-python
```

---

## ▶️ Running the App

### Build & Start containers
```bash
docker-compose up --build -d
```

### Stop containers
```bash
docker-compose down
```

### Restart after changes
```bash
docker-compose up --build -d
```

---

## 🔍 Testing the Application

### 1. Health Check
```bash
curl -v http://localhost:8080/healthz
```
Expected:
```json
{"status":"ok","detail":"ok"}
```

### 2. List Notes
```bash
curl http://localhost:8080/notes
```

### 3. Add New Note
```bash
curl -X POST http://localhost:8080/notes      -H "Content-Type: application/json"      -d '{"content":"Study Kubernetes"}'
```

---

## 🌍 Access from Browser
Open:
```
http://<EC2-PUBLIC-IP>:8080
```
> ⚠️ Make sure **port 8080** is open in the **EC2 Security Group**.

---

## 🛠 Troubleshooting

### Check which process is using the port
```bash
sudo netstat -tulpn | grep 8080
```

### Kill a process by PID
```bash
sudo kill -9 <PID>
```

### Test MySQL connection
```bash
mysql -h <db_host> -u <user> -p
```

---

## ✅ Health Check Function (Python)
```python
def check_ready():
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        cur.fetchall()
        cur.close()
        conn.close()
        return True, "ok"
    except Exception as e:
        return False, str(e)
```
---

## 📬 Author

**Name:** Aya Elhwary  
**Track:** DevOps  
**Email:** elhwarya810@gmail.com

---

## 📄 License

This project is licensed under the **MIT License** – you are free to use, modify, and distribute this software, provided that proper credit is given to the author.
