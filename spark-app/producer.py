import mysql.connector
from faker import Faker
import random
import time

# Configuración de conexión
db_config = {
    'host': 'mysql',
    'user': 'root',
    'password': 'root',
    'database': 'db_movies_netflix_transact'
}

fake = Faker()

# Función para generar un movieID único
def generate_movie_id():
    return fake.unique.bothify(text='MV######')  # Ej: MV123456

# INSERT
def insert_movie(cursor):
    movie_id = generate_movie_id()
    title = fake.sentence(nb_words=3).replace('.', '')
    release_date = fake.date_between(start_date='-30y', end_date='today')
    language = random.choice(['English', 'Spanish', 'French', 'Japanese', 'Korean', None])
    link = fake.url()[:50] if random.random() < 0.7 else None

    sql = """
        INSERT INTO Movie (movieID, movieTitle, releaseDate, originalLanguage, link)
        VALUES (%s, %s, %s, %s, %s)
    """
    cursor.execute(sql, (movie_id, title, release_date, language, link))
    print(f"🟢 INSERT: {movie_id} → '{title}' ({release_date}) [{language}]")

# UPDATE
def update_movie(cursor):
    cursor.execute("SELECT movieID FROM Movie ORDER BY RAND() LIMIT 1")
    result = cursor.fetchone()
    if result:
        movie_id = result[0]
        new_title = fake.sentence(nb_words=2).replace('.', '')
        new_language = random.choice(['English', 'Spanish', 'German', 'Mandarin'])
        sql = """
            UPDATE Movie SET movieTitle = %s, originalLanguage = %s WHERE movieID = %s
        """
        cursor.execute(sql, (new_title, new_language, movie_id))
        print(f"🟡 UPDATE: {movie_id} → title='{new_title}', language='{new_language}'")

# DELETE
def delete_movie(cursor):
    cursor.execute("SELECT movieID FROM Movie ORDER BY RAND() LIMIT 1")
    result = cursor.fetchone()
    if result:
        movie_id = result[0]

        # Eliminar dependencias en orden
        cursor.execute("DELETE FROM Movie_Gender WHERE movieId = %s", (movie_id,))
        cursor.execute("DELETE FROM Participant WHERE movieId = %s", (movie_id,))
        cursor.execute("DELETE FROM Movie WHERE movieID = %s", (movie_id,))
        print(f"🔴DELETE: {movie_id} eliminada con sus dependencias.")

# Producer principal
def random_producer():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    try:
        while True:
            action = random.choice(['insert', 'update', 'delete'])
            if action == 'insert':
                insert_movie(cursor)
            elif action == 'update':
                update_movie(cursor)
            elif action == 'delete':
                delete_movie(cursor)

            conn.commit()
            time.sleep(6)  
            
    except KeyboardInterrupt:
        print("⏹️ Producer detenido por el usuario.")
    finally:
        cursor.close()
        conn.close()

# 🚀 Ejecutar
if __name__ == "__main__":
    random_producer()