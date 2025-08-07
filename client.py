import pygame
import socket
import pickle
import threading
import sys

# Налаштування клієнта
SERVER_IP = "127.0.0.1" 
PORT = 5555
ADDR = (SERVER_IP, PORT)

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    client.connect(ADDR)
except socket.error as e:
    print(f"Помилка з'єднання: {e}")
    sys.exit()

# Налаштування Pygame
pygame.init()
SCREEN_SIZE = 600
screen = pygame.display.set_mode((SCREEN_SIZE, SCREEN_SIZE))
pygame.display.set_caption("Хрестики-нулики")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LINE_COLOR = (50, 50, 50)
FONT = pygame.font.Font(None, 150)
SMALL_FONT = pygame.font.Font(None, 50)

# Глобальні змінні
player_id = None
board = [" " for _ in range(9)]
game_active = False
my_turn = False
symbols = ["X", "O"]

def draw_board():
    screen.fill(WHITE)
    pygame.draw.line(screen, LINE_COLOR, (SCREEN_SIZE // 3, 0), (SCREEN_SIZE // 3, SCREEN_SIZE), 5)
    pygame.draw.line(screen, LINE_COLOR, (SCREEN_SIZE // 3 * 2, 0), (SCREEN_SIZE // 3 * 2, SCREEN_SIZE), 5)
    pygame.draw.line(screen, LINE_COLOR, (0, SCREEN_SIZE // 3), (SCREEN_SIZE, SCREEN_SIZE // 3), 5)
    pygame.draw.line(screen, LINE_COLOR, (0, SCREEN_SIZE // 3 * 2), (SCREEN_SIZE, SCREEN_SIZE // 3 * 2), 5)
    
    for i in range(9):
        row = i // 3
        col = i % 3
        if board[i] == "X":
            text = FONT.render("X", True, BLACK)
            text_rect = text.get_rect(center=((col * (SCREEN_SIZE // 3)) + (SCREEN_SIZE // 6),
                                            (row * (SCREEN_SIZE // 3)) + (SCREEN_SIZE // 6)))
            screen.blit(text, text_rect)
        elif board[i] == "O":
            text = FONT.render("O", True, BLACK)
            text_rect = text.get_rect(center=((col * (SCREEN_SIZE // 3)) + (SCREEN_SIZE // 6),
                                            (row * (SCREEN_SIZE // 3)) + (SCREEN_SIZE // 6)))
            screen.blit(text, text_rect)

    pygame.display.flip()

def get_move_from_click(pos):
    x, y = pos
    row = y // (SCREEN_SIZE // 3)
    col = x // (SCREEN_SIZE // 3)
    return row * 3 + col

def network_thread():
    global board, game_active, my_turn
    try:
        initial_data_raw = client.recv(4096)
        initial_data = pickle.loads(initial_data_raw)
        
        # Отримуємо ID гравця і початкове поле
        global player_id
        player_id = initial_data['player_id']
        board = initial_data['board']
        print(f"Ти гравець {player_id+1}. Твій символ: {symbols[player_id]}")
        game_active = True
        if player_id == 0:
            my_turn = True

    except socket.error as e:
        print(f"Помилка під час отримання початкових даних: {e}")
        return

    while True:
        try:
            data = client.recv(4096)
            if not data:
                break
            message = pickle.loads(data)
            
            if isinstance(message, list):
                board = message
                my_turn = not my_turn  # Змінюємо хід
            elif message == "win":
                game_active = False
                if my_turn:
                    print("Ти переміг!")
                else:
                    print("Ти програв.")
            elif message == "draw":
                game_active = False
                print("Нічия!")
            elif message == "invalid":
                print("Недійсний хід. Спробуй ще раз.")
                my_turn = True # Повертаємо хід гравцю
        except socket.error:
            break
    print("З'єднання з сервером втрачено.")
    pygame.quit()
    sys.exit()

def main():
    global my_turn, game_active
    
    # Запускаємо потік для мережевого обміну даними
    network = threading.Thread(target=network_thread)
    network.daemon = True # Потік завершиться, коли основна програма закриється
    network.start()
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                client.close()
            
            if event.type == pygame.MOUSEBUTTONDOWN and game_active and my_turn:
                if pygame.mouse.get_pressed()[0]:
                    move = get_move_from_click(event.pos)
                    if board[move] == " ":
                        client.send(pickle.dumps(move))

        draw_board()
    
    pygame.quit()

if __name__ == "__main__":
    main()