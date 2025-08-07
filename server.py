import socket
import threading
import pickle

# Налаштування сервера
SERVER_IP = "0.0.0.0"
PORT = 5555
ADDR = (SERVER_IP, PORT)

# Створюємо сокет
try:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(ADDR)
    server.listen(2)
    print(f"Сервер запущено. Очікую на підключення гравців на {SERVER_IP}:{PORT}...")
except Exception as e:
    print(f"Помилка при запуску сервера: {e}")
    exit()

# Ігрові змінні
board = [" " for _ in range(9)]
turn = 0
players = []
symbols = ["X", "O"]

def check_win():
    # Перевірка всіх варіантів перемоги
    win_combinations = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]
    for combo in win_combinations:
        if board[combo[0]] == board[combo[1]] == board[combo[2]] != " ":
            return True
    return False

def check_draw():
    return " " not in board

def handle_client(conn, player_id):
    global turn, board
    
    initial_data = {
        'player_id': player_id,
        'board': board,
        'symbol': symbols[player_id]
    }
    
    try:
        conn.send(pickle.dumps(initial_data))
    except Exception as e:
        print(f"Помилка при відправленні даних гравцю {player_id}: {e}")
        conn.close()
        return

    while True:
        try:
            data = conn.recv(4096)
            if not data:
                break
            
            move = pickle.loads(data)
            
            if turn == player_id and board[move] == " ":
                board[move] = symbols[player_id]
                
                # Відправляємо оновлене поле всім гравцям
                for p in players:
                    p.send(pickle.dumps(board))
                
                if check_win():
                    print(f"Гравець {player_id+1} переміг!")
                    for p in players:
                        p.send(pickle.dumps("win"))
                    break
                elif check_draw():
                    print("Нічия!")
                    for p in players:
                        p.send(pickle.dumps("draw"))
                    break
                
                turn = 1 - turn
            else:
                conn.send(pickle.dumps("invalid"))
        except Exception as e:
            print(f"Помилка обробки даних від гравця {player_id}: {e}")
            break
            
    print(f"Гравець {player_id+1} відключився.")
    if conn in players:
        players.remove(conn)
    conn.close()

def main():
    player_id = 0
    try:
        while len(players) < 2:
            conn, addr = server.accept()
            print(f"Гравець {addr} підключився.")
            players.append(conn)
            
            thread = threading.Thread(target=handle_client, args=(conn, player_id))
            thread.daemon = True
            thread.start()
            player_id += 1
    except KeyboardInterrupt:
        print("Сервер зупинено.")
    finally:
        server.close()

if __name__ == "__main__":
    main()