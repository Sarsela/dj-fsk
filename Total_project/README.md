cd flask_part
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cd django_part
cd django_service
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt


python manage.py makemigrations delivery
python manage.py migrate
python manage.py createsuperuser
