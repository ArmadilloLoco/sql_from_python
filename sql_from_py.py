import psycopg2


def create_db(conn):
    '''1. Создать таблицы'''
    with conn.cursor() as cur:
        cur.execute('''
            CREATE TABLE IF NOT EXISTS client
                    (id SERIAL PRIMARY KEY,
                    name varchar(100),
                    last_name varchar(100),
                    email varchar(100),
                    phones varchar(100));
            ''')
        cur.execute('''
            CREATE TABLE IF NOT EXISTS phone
                (id SERIAL PRIMARY KEY,
                phone varchar(100),
                client_id integer REFERENCES client(id));
            ''')
    conn.commit()
    print("Таблицы созданы")

def add_client(conn, first_name, last_name, email, phones=None):
    '''2. Добавить нового клиента'''
    with conn.cursor() as cur:
        cur.execute('''
            INSERT INTO client (name, last_name, email)
            VALUES (%s, %s, %s)
            RETURNING id;
            ''', (first_name, last_name, email))
        client_id = cur.fetchone()[0]
        if phones:
            for phone in phones:
                cur.execute('''
                    INSERT INTO phone (phone, client_id)
                    VALUES (%s, %s);
                    ''', (phone, client_id))
    conn.commit()
    print(f"Клиент {first_name} {last_name} добавлен")

def add_phone(conn, client_id, phone):
    '''3. Добавить телефон существующему клиенту'''
    with conn.cursor() as cur:
        cur.execute('''
            INSERT INTO phone (phone, client_id)
            VALUES (%s, %s);
            ''', (phone, client_id))
    conn.commit()
    print(f'Клиенту с id {client_id} добавлен телефон {phone}')


def update_client(conn, client_id, first_name=None, last_name=None, email=None, phones=None):
    '''4. Обновить данные клиента'''
    with conn.cursor() as cur:
        cur.execute('''
                    UPDATE client
                    SET name = %s, last_name = %s, email = %s
                    WHERE id = %s;
                    ''', (first_name, last_name, email, client_id))
        if phones:
            for phone in phones:
                cur.execute('''
                    UPDATE phone
                    SET phone = %s
                    WHERE client_id = %s;
                    ''', (phone, client_id))
    conn.commit()
    print(f'Клиент {client_id} обновлен')

def delete_phone(conn, client_id, phone):
    '''5. Удалить телефон клиента'''
    with conn.cursor() as cur:
        if phone:
            with conn.cursor() as cur:
                cur.execute('''
                    DELETE FROM phone
                    WHERE client_id = %s AND phone = %s;
                    ''', (client_id, phone))
            conn.commit()
            print(f'Телефон {phone} удален у клиента с id {client_id}')

def delete_client(conn, client_id):
    '''5. Удалить клиента'''
    with conn.cursor() as cur:
        if client_id:
            cur.execute('''
                DELETE FROM client
                WHERE id = %s;
                ''', (client_id,))
        conn.commit()
        print(f'Клиент с id {client_id} удален')

def find_client(conn, first_name=None, last_name=None, email=None, phone=None):
    '''6. Найти клиента'''
    with conn.cursor() as cur:
        if first_name:
            cur.execute('''
                SELECT * FROM client
                WHERE name = %s;
                ''', (first_name,))
            return cur.fetchall()
        if last_name:
            cur.execute('''
                SELECT * FROM client
                WHERE last_name = %s;
                ''', (last_name,))
            return cur.fetchall()
        if email:
            cur.execute('''
                SELECT * FROM client
                WHERE email LIKE %s;
                ''', ('%' + email + '%',))
            return cur.fetchall()
        if phone:
            cur.execute('''
                SELECT * FROM phone
                WHERE phone LIKE %s;
                ''', ('%' + phone + '%',))
            return cur.fetchall()

# =======================
# Демонстрация работы
if __name__ == "__main__":
    conn = psycopg2.connect(host='localhost',
                            database='phonebook',
                            user='postgres',
                            password='admin',
                            port='5432') # connect to that database
    # 1. Создать таблицы
    create_db(conn)

    # 2. Добавить нового клиента
    client1_id = add_client(conn, "Иван", "Петров", "ivan@example.com", ["+79011234567", "+79027654321"])
    client2_id = add_client(conn, "Мария", "Смирнова", "maria@example.com")

    # 3. Добавить телефон существующему клиенту
    add_phone(conn, client2_id, "+79031122334")

    # 4. Обновить данные клиента
    update_client(conn, client1_id, first_name="Иван", last_name="Иванов", email="ivan_new@example.com")

    # 5. Удалить телефон клиента
    delete_phone(conn, client1_id, "+79011234567")

    # 6. Найти клиента
    print("\nПоиск клиента по имени:")
    print(find_client(conn, first_name="Иван"))

    print("\nПоиск клиента по телефону:")
    print(find_client(conn, phone="+7903"))

    print("\nПоиск клиента по email:")
    print(find_client(conn, email="maria"))

    # 7. Удалить клиента
    delete_client(conn, client1_id)
    delete_client(conn, client2_id)

    conn.close()
    