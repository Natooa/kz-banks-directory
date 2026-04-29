#!/bin/sh

echo "⏳ Ожидаем PostgreSQL..."
while ! nc -z $DB_HOST $DB_PORT; do
  sleep 0.5
done
echo "✅ PostgreSQL готов!"

echo "📦 Создаём миграции если нужно..."
python manage.py makemigrations --noinput

echo "📦 Применяем миграции..."
python manage.py migrate --noinput

echo "📊 Проверяем наличие данных о банках..."
BANK_COUNT=$(python manage.py shell -c "from banks.models import Bank; print(Bank.objects.count())" 2>/dev/null)

if [ "$BANK_COUNT" = "0" ] || [ -z "$BANK_COUNT" ]; then
  echo "🌐 Данных нет — запускаем парсер egov.kz..."
  python manage.py parse_banks || {
    echo "⚠️  Парсер не отработал, загружаем фикстуры..."
    python manage.py loaddata banks/fixtures/banks.json 2>/dev/null || true
  }
else
  echo "ℹ️  В БД уже $BANK_COUNT банков, пропускаем парсинг"
fi

echo "🚀 Запускаем Django сервер..."
exec python manage.py runserver 0.0.0.0:8000