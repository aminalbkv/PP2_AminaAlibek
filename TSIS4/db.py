import psycopg2
from contextlib import closing
from config import DB_CONFIG


# Connect to PostgreSQL
def connect():
    return psycopg2.connect(**DB_CONFIG)


# Create player or get existing player ID
def get_player_id(username):
    with closing(connect()) as conn:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO players (username)
                    VALUES (%s)
                    ON CONFLICT (username)
                    DO UPDATE SET username = EXCLUDED.username
                    RETURNING id
                """, (username,))

                return cur.fetchone()[0]


# Save game result
def save_result(player_id, score, level):
    with closing(connect()) as conn:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO game_sessions
                    (player_id, score, level_reached)
                    VALUES (%s, %s, %s)
                """, (player_id, score, level))


# Get player's personal best
def get_personal_best(player_id):
    with closing(connect()) as conn:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COALESCE(MAX(score), 0)
                    FROM game_sessions
                    WHERE player_id = %s
                """, (player_id,))

                return cur.fetchone()[0]


# Get top 10 scores
def get_leaderboard():
    with closing(connect()) as conn:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        players.username,
                        game_sessions.score,
                        game_sessions.level_reached,
                        game_sessions.played_at
                    FROM game_sessions
                    JOIN players
                    ON players.id = game_sessions.player_id
                    ORDER BY game_sessions.score DESC,
                             game_sessions.played_at ASC
                    LIMIT 10
                """)

                return cur.fetchall()


# Test database connection
if __name__ == "__main__":
    with closing(connect()) as conn:
        print("Database connected successfully!")