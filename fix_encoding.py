#Этот файл я создал потому что мне писало ошибку что некоторые файлы были в формате UTF-16, когда надо в UTF-8. Я у чата GPT спросил что делать и он сказал создать этот файл ツ
import os

def convert_file_to_utf8(filepath):
    """Конвертирует файл в UTF-8"""
    try:

        with open(filepath, 'r', encoding='utf-16') as f:
            content = f.read()

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✓ Конвертирован: {filepath}")
        return True
        
    except Exception as e:
        print(f"✗ Ошибка с файлом {filepath}: {e}")
        return False

files_to_convert = [
    'templates/products/catalog.html',
    'templates/products/product_detail.html',
    'templates/cart/cart.html',
    'templates/orders/order_create.html',
    'templates/accounts/profile.html',
    'templates/accounts/login.html',
    'templates/accounts/register.html',
    'templates/core/contacts.html',
]

print("Конвертация файлов из UTF-16 в UTF-8...")
print("-" * 40)

for file in files_to_convert:
    if os.path.exists(file):
        convert_file_to_utf8(file)
    else:
        print(f"⚠ Файл не найден: {file}")

print("-" * 40)
print("Готово! Все файлы должны быть в UTF-8.")