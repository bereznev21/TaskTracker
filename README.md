
В БД PostgreSQL создать роль:
sudo -u postgres psql
CREATE USER user_tt WITH PASSWORD '12345';
CREATE DATABASE tasktracker OWNER user_tt;


python3 manage.py makemigrations
python3 manage.py migrate