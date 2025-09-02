import random
import pygame
from math import floor
from itertools import combinations
import copy

WIDTH, HEIGHT = 560, 700

class Board:
    def __init__(self):
        self.board = [[None for _ in range(8)] for _ in range(8)]
        
    def place_block(self, x, y, block):
        for square in block.squares:
            self.board[y + square[1]][x + square[0]] = block.color

    def check_valid(self, x, y, block):
        for square in block.squares:
            if not (0 <= x + square[0] < 8 and 0 <= y + square[1] < 8):
                return False
            if self.board[y + square[1]][x + square[0]] is not None:
                return False
        return True
    
    def clear_full_rows_and_columns(self):
        full_rows = [i for i in range(8) if all(self.board[i][j] is not None for j in range(8))]
        full_cols = [j for j in range(8) if all(self.board[i][j] is not None for i in range(8))]
        
        for row in full_rows:
            for j in range(8):
                self.board[row][j] = None
                
        for col in full_cols:
            for i in range(8):
                self.board[i][col] = None
                
        return len(full_rows) +  len(full_cols), full_rows, full_cols
    
    def is_lost(self, hand):
        # Check if any block in hand can be placed on the board
        for block in hand:
            if block is None:
                continue
            for y in range(8):
                for x in range(8):
                    if self.check_valid(x, y, block):
                        return False
        return True
    
    def evaluate_block(self, block, x, y):
        cleared_rows = set()
        cleared_cols = set()
        temp_board = [row[:] for row in self.board]
        for square in block.squares:
            bx, by = x + square[0], y + square[1]
            temp_board[by][bx] = block.color

        for i in range(8):
            if all(temp_board[i][j] is not None for j in range(8)):
                cleared_rows.add(i)
        for j in range(8):
            if all(temp_board[i][j] is not None for i in range(8)):
                cleared_cols.add(j)
        return list(cleared_rows), list(cleared_cols)

    
    def generate_initial(self, hand):
        for i in range(8):
            for j in range(8):
                if (i == 0 and j == 0) or random.random() > 0.3:
                    self.board[i][j] = random.choice(['red', 'green', 'blue', 'yellow', 'purple', 'teal'])
                else:
                    if i > 0:
                        self.board[i][j] = self.board[i - 1][j]
                    elif j > 0:
                        self.board[i][j] = self.board[i][j - 1]
                    else:
                        print("error, this should never run")
                        self.board[i][j] = random.choice(['red', 'green', 'blue', 'yellow', 'purple', 'teal'])

        for block in hand:
            block_width = max([s[0] for s in block.squares]) + 1
            block_height = max([s[1] for s in block.squares]) + 1

            b_x = random.randrange(0, 8 - block_width)
            b_y = random.randrange(0, 8 - block_height)

            for square in block.squares:
                self.board[b_y + square[1]][b_x + square[0]] = None

        full_rows = [i for i in range(8) if all(self.board[i][j] is not None for j in range(8))]
        full_cols = [j for j in range(8) if all(self.board[i][j] is not None for i in range(8))]

        for r in full_rows:
            self.board[r][random.randrange(8)] = None
        for c in full_cols:
            self.board[random.randrange(8)][r] = None

        self.clear_full_rows_and_columns() #just in case

    def find_clear_block(self):
        rs = random.sample(Block.shapes, len(Block.shapes))
        for shape in rs: #for each shape
            for i in range(4): #for all rot
                s = Block.rotate(shape, i * 90) #rot
                b = Block(random.choice(['red', 'green', 'blue', 'yellow', 'purple', 'teal']), s) #create
                block_width = max([sq[0] for sq in s]) + 1
                block_height = max([sq[1] for sq in s]) + 1

                for r in range(8 - block_width): #for each pos
                    for c in range(8 - block_height):
                        if self.check_valid(r, c, b):
                            x, y = self.evaluate_block(b, r, c)
                            clears = len(x) + len(y)
                            if clears > 0:
                                return b
                s = Block.mirror(s)
                b = Block(random.choice(['red', 'green', 'blue', 'yellow', 'purple', 'teal']), s)
                block_width = max([sq[0] for sq in s]) + 1
                block_height = max([sq[1] for sq in s]) + 1

                for r in range(8):
                    for c in range(8):
                        if self.check_valid(r, c, b):
                            x, y = self.evaluate_block(b, r, c)
                            clears = len(x) + len(y)
                            if clears > 0:
                                return b
                            
    def find_clear_block(temp_board):
        rs = random.sample(Block.shapes + [[(0, 0)], [(0, 0), (1, 1), (2, 2)]], len(Block.shapes) + 2)
        col = random.choice(['red', 'green', 'blue', 'yellow', 'purple', 'teal'])
        for shape in rs:
            for i in range(4): #for all rot
                s = Block.rotate(shape, i * 90) #rot
                b = Block(col, s) #create
                block_width = max([sq[0] for sq in s]) + 1
                block_height = max([sq[1] for sq in s]) + 1

                for r in range(8 - block_width): #for each pos
                    for c in range(8 - block_height):
                        if temp_board.check_valid(c, r, b):
                            x, y = temp_board.evaluate_block(b, c, r)
                            clears = len(x) + len(y)
                            if clears > 0:
                                temp_board.place_block(c, r, b)
                                temp_board.clear_full_rows_and_columns()
                                return b
                s = Block.mirror(s)
                b = Block(col, s)
                block_width = max([sq[0] for sq in s]) + 1
                block_height = max([sq[1] for sq in s]) + 1

                for r in range(8):
                    for c in range(8):
                        if temp_board.check_valid(c, r, b):
                            x, y = temp_board.evaluate_block(b, c, r)
                            clears = len(x) + len(y)
                            if clears > 0:
                                temp_board.place_block(c, r, b)
                                temp_board.clear_full_rows_and_columns()
                                return b

    def find_optimal_clear_block(temp_board):
        rs = random.sample(Block.shapes + [[(0, 0)], [(0, 0), (1, 1), (2, 2)]], len(Block.shapes) + 2)
        col = random.choice(['red', 'green', 'blue', 'yellow', 'purple', 'teal'])
        most_clear = 0
        block = None
        pos = None
        for shape in rs:
            for i in range(4): #for all rot
                s = Block.rotate(shape, i * 90) #rot
                b = Block(col, s) #create
                block_width = max([sq[0] for sq in s]) + 1
                block_height = max([sq[1] for sq in s]) + 1

                for r in range(8 - block_width): #for each pos
                    for c in range(8 - block_height):
                        if temp_board.check_valid(c, r, b):
                            x, y = temp_board.evaluate_block(b, c, r)
                            clears = len(x) + len(y)
                            if clears > most_clear:
                                most_clear = clears
                                block = b
                                pos = (c, r)
                s = Block.mirror(s)
                b = Block(col, s)
                block_width = max([sq[0] for sq in s]) + 1
                block_height = max([sq[1] for sq in s]) + 1

                for r in range(8):
                    for c in range(8):
                        if temp_board.check_valid(c, r, b):
                            x, y = temp_board.evaluate_block(b, c, r)
                            clears = len(x) + len(y)
                            if clears > most_clear:
                                most_clear = clears
                                block = b
                                pos = (c, r)

        if block is not None:
            temp_board.place_block(*pos, block)
            temp_board.clear_full_rows_and_columns()
        return block
        

    
    def __str__(self):
        return '\n'.join([' '.join(['.' if cell is None else cell[0] for cell in row]) for row in self.board])
    
class Block:
    shapes = [
        [(0, 0), (1, 0)],  # 1x2
        [(0, 0), (1, 0), (2, 0)],  # 1x3
        [(0, 0), (1, 0), (2, 0), (3, 0)],  # 1x4
        [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)],  # 1x5
        [(0, 0), (1, 0), (0, 1)],  # 2x2 L
        [(0, 0), (1, 0), (2, 0), (0, 1)],  # 2x3
        [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],  # 2x3 rectangle
        [(0, 0), (1, 0), (0, 1), (1, 1)],  # 2x2 square 
        [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)],  # 3x3 square
        [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2)],  # 3x3 L
        [(0, 0), (1, 0), (2, 0), (1, 1)],  # 2x3 T
        [(0, 0), (1, 0), (1, 1), (2, 1)],  # 2x3 S
        [(0, 0), (1, 1)] # diagonalx
    ]
    def __init__(self, color=None, squares=None, easy=False):
        if color is None or squares is None:
            if easy:
                squares, color = Block.random_easy_shape()
            else:
                squares, color = Block.random_shape()
        self.color = color
        self.squares = squares  # List of (x, y) tuples relative to the block's position

    def rotate(squares, degrees):
        if degrees == 90:
            return [(y, -x) for x, y in squares]
        elif degrees == 180:
            return [(-x, -y) for x, y in squares]
        elif degrees == 270:
            return [(-y, x) for x, y in squares]
        else:
            return squares
        
    def mirror(squares):
        return [(x, -y) for x, y in squares]
    
    def random_shape():
        pre_transform = random.choice(Block.shapes)
        color =  random.choice(['red', 'green', 'blue', 'yellow', 'purple', 'teal'])
        shape = Block.rotate(pre_transform, random.choice([0, 90, 180, 270]))
        if random.random() < 0.5:
            shape = Block.mirror(pre_transform)

        # Shift all squares so the minimum x and y are zero (make all coordinates positive)
        min_x = min([s[0] for s in shape])
        min_y = min([s[1] for s in shape])
        shape = [(x - min_x, y - min_y) for x, y in shape]
        return shape, color
    
    def random_easy_shape():
        pre_transform = random.choices(Block.shapes, cum_weights=[9, 18, 27, 36, 45, 53, 62, 71, 78, 85, 92, 97, 100], k =1)[0]
        color =  random.choice(['red', 'green', 'blue', 'yellow', 'purple', 'teal'])
        shape = Block.rotate(pre_transform, random.choice([0, 90, 180, 270]))
        if random.random() < 0.5:
            shape = Block.mirror(pre_transform)

        # Shift all squares so the minimum x and y are zero (make all coordinates positive)
        min_x = min([s[0] for s in shape])
        min_y = min([s[1] for s in shape])
        shape = [(x - min_x, y - min_y) for x, y in shape]
        return shape, color
    
    def __str__(self):
        return f"Block(color={self.color}, squares={self.squares})"

def convert_from_pygame(x, y, width, height):
    # Convert pygame coordinates to board coordinates
    buffer = 100
    board_size = min(width, height) - 2 * buffer
    cell_size = board_size // 8
    board_left = (width - board_size) // 2
    board_top = (height - board_size) // 2

    # Calculate the cell indices
    cell_x = (x - board_left) / cell_size
    cell_y = (y - board_top) / cell_size

    return cell_x, cell_y #float

def get_color(color):
    if color:
        if color == 'red':
            fill = (220, 50, 50)
        elif color == 'green':
            fill = (50, 220, 50)
        elif color == 'blue':
            fill = (50, 50, 220)
        elif color == 'yellow':
            fill = (220, 220, 50)
        elif color == 'purple':
            fill = (150, 50, 150)
        elif color == 'teal':
            fill = (50, 150, 150)
        else:
            fill = (220, 220, 220)
    else:
        fill = (60, 60, 60)
    return fill

def draw_selected_block(screen, block, x, y, cell_size, valid=True): #x,y is the top-left corner of the block
    if valid:
        c = get_color(block.color)
    else:
        c = (150, 150, 150) #incorrect color for invalid placement
    
    for square in block.squares:
        square_x = x + square[0] * cell_size
        square_y = y + square[1] * cell_size
        pygame.draw.rect(screen, c, (square_x, square_y, cell_size-2, cell_size-2), border_radius=6)        

def draw_hand_block(screen, block, x, y, cell_size):
    if block is None:
        return
    c = get_color(block.color)
    for square in block.squares:
        square_x = x + square[0] * cell_size
        square_y = y + square[1] * cell_size
        pygame.draw.rect(screen, c, (square_x, square_y, cell_size-2, cell_size-2), border_radius=3)

def draw_hand(screen, blocks, board_size):
    positions = [WIDTH // 4, WIDTH // 2, 3 * WIDTH // 4]
    cell_size = board_size // 8
    top_padding = (HEIGHT - board_size) // 2
    for i, block in enumerate(blocks):
        if block is None:
            continue
        block_width = max([s[0] for s in block.squares]) + 1
        block_height = max([s[1] for s in block.squares]) + 1
        block_pixel_width = block_width * cell_size
        block_pixel_height = block_height * cell_size
        # Center the block so its middle is at the desired position
        x = positions[i] - block_pixel_width // 4
        y = HEIGHT - cell_size/2 - top_padding/2 - block_pixel_height // 4  # Center vertically
        draw_hand_block(screen, block, x, y, cell_size/2)

def hand_block_index(x, y, board_size, hand):
    cell_size = board_size // 16
    top_padding = (HEIGHT - board_size) // 2
    for i, each in enumerate(hand):
        if each is None:
            continue
        block_width = max([s[0] for s in each.squares]) + 1
        block_height = max([s[1] for s in each.squares]) + 1
        block_pixel_width = block_width * cell_size
        block_pixel_height = block_height * cell_size
        center = ((i + 1) * WIDTH // 4)
        for square in each.squares:
            square_x = center - block_pixel_width // 2 + square[0] * cell_size
            square_y = HEIGHT - cell_size - top_padding/2 - block_pixel_height // 2 + square[1] * cell_size
            if square_x - 10 <= x <= square_x + 10 + cell_size and square_y - 10 <= y <= square_y + 10 + cell_size:
                return i
            
def calculate_relative_pos(x, y, block, ind, cell_size):
    # Calculate the relative position of the block in hand
    center = (WIDTH // 4) * (ind + 1)
    block_width = max([s[0] for s in block.squares]) + 1
    block_height = max([s[1] for s in block.squares]) + 1
    block_pixel_width = block_width * cell_size
    block_pixel_height = block_height * cell_size

    rel_x = x - (center - block_pixel_width // 2)
    rel_y = y - (HEIGHT - cell_size - 20 - block_pixel_height // 2)
    return rel_x, rel_y
        
high_score = 0

def main(easy=False, ultra_easy=False):
    board = Board()
    blocks = [Block(easy=easy) for _ in range(3)]  # Create a few random blocks
    board.generate_initial(blocks)
    pygame.init()
    # Set initial window size
    global WIDTH, HEIGHT
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Block Blast")
    clock = pygame.time.Clock()
    running = True
    selected = None
    selected_relative_pos = None
    selected_ind = None
    mouse_x, mouse_y = 0, 0
    combo = 0
    combo_reset_counter = 4
    points = 0
    global high_score
    display_text = None
    display_text_timer = 0
    display_text_position = None
    display_points = None
    display_points_timer = 0
    display_points_position = None

    clear_animation_timer = 0
    clear_rows = []
    clear_cols = []
    pt_font = pygame.font.Font(None, 48)
    while running:
        clock.tick(60)

        screen.fill((30, 30, 30))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True
            elif event.type == pygame.VIDEORESIZE:
                WIDTH, HEIGHT = event.w, event.h
                screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                ind = hand_block_index(mouse_x, mouse_y, (min(WIDTH, HEIGHT) - 2 * buffer), blocks)
                if ind is not None:
                    selected = blocks[ind]
                    selected_ind = ind
                    selected_relative_pos = calculate_relative_pos(mouse_x, mouse_y, selected, ind, (min(WIDTH, HEIGHT) - 2 * buffer) // 8)
                    blocks[ind] = None  # Remove the block from hand
            elif event.type == pygame.MOUSEMOTION:
                mouse_x, mouse_y = event.pos
            elif event.type == pygame.MOUSEBUTTONUP:
                if selected:
                    adj_x = mouse_x - selected_relative_pos[0] if selected_relative_pos else mouse_x
                    adj_y = mouse_y - selected_relative_pos[1] if selected_relative_pos else mouse_y
                    cell_x, cell_y = convert_from_pygame(adj_x, adj_y, WIDTH, HEIGHT)
                    cell_x = floor(cell_x + 0.5)
                    cell_y = floor(cell_y + 0.5) # Center of the cell
                    if board.check_valid(cell_x, cell_y, selected):
                        board.place_block(cell_x, cell_y, selected)
                        points += len(selected.squares)  # Add points for placing the block
                        cleared_amount, clear_rows, clear_cols = board.clear_full_rows_and_columns()
                        if cleared_amount > 0:
                            clear_animation_timer = 15
                            combo_reset_counter = 4  # Reset combo counter
                            combo += cleared_amount
                            if combo > 1:
                                combo_text = pt_font.render(f"Combo {combo - 1}", True, (255, 255, 0))
                                combo_rect = combo_text.get_rect(center=(board_left + cell_x * cell_size + cell_size // 2, board_top + cell_y * cell_size + cell_size // 2))
                                screen.blit(combo_text, combo_rect)
                                display_text = pt_font.render(f"Combo {combo - 1}", True, (255, 255, 0))
                                display_text_timer = 30  # Display for 1 second at 60 FPS
                                display_text_position = (board_left + cell_x * cell_size + cell_size // 2, board_top + cell_y * cell_size + cell_size // 2)
                        elif combo > 0:
                            if combo_reset_counter > 0:
                                combo_reset_counter -= 1
                                if combo_reset_counter <= 0:
                                    combo = 0
                            else:
                                combo = 0
                        base_pts = [10, 30, 60, 100, 150, 210][cleared_amount - 1] if cleared_amount > 0 else 0#single is 10, double 20, triple 60???
                        mult = combo + combo // 5 #mult = combo c<10, mult = combo + 1 c<20, mult = combo+2 c<30
                        base_pts *= mult
                        if base_pts > 0:
                            display_points = pt_font.render(f"+{base_pts}", True, (255, 255, 0))
                            display_points_timer = 30  # Display for 1 second at 60 FPS
                            display_points_position = (board_left + cell_x * cell_size + cell_size // 2, board_top + cell_y * cell_size + cell_size // 2)
                            points += base_pts
                        if points > high_score:
                            high_score = points
                        selected = None
                        selected_ind = None
                        selected_relative_pos = None
                    else:
                        blocks[selected_ind] = selected  # Put the block back in hand
                        selected = None
                        selected_ind = None
        
        if selected is None:
            empty = True
            for each in blocks:
                if each is not None:
                    empty = False
                    break
            
            if empty:
                # If hand is empty, refill it with new blocks
                blocks = [Block(easy=easy) for _ in range(3)]
                # Check all combinations of 2 blocks in hand for possible moves
                for combo_blocks in combinations([b for b in blocks if b is not None], 2):
                    if board.is_lost(list(combo_blocks)):
                        blocks = [Block(easy=easy) for _ in range(3)]  # 2-block safety resets
                        break
                
                temp = copy.deepcopy(board)
                for i in range(3):
                    if ultra_easy or random.random() < (0.1 if easy else 0.05): #10% chance for best
                        b = Board.find_optimal_clear_block(temp)
                        if b is not None:
                            blocks[i] = b
                    elif random.random() < (0.33 if easy else 0.15): #30% chance for good, 14% if hard
                        b = Board.find_clear_block(temp)
                        if b is not None:
                            blocks[i] = b
                
                selected = None
                selected_ind = None
                selected_relative_pos = None

        buffer = 100
        board_size = min(WIDTH, HEIGHT) - 2 * buffer
        cell_size = board_size // 8
        board_left = (WIDTH - board_size) // 2
        board_top = (HEIGHT - board_size) // 2

        # Draw board cells
        for y in range(8):
            for x in range(8):
                cell_x = board_left + x * cell_size
                cell_y = board_top + y * cell_size
                color = board.board[y][x]
                fill = get_color(color)
                pygame.draw.rect(screen, fill, (cell_x, cell_y, cell_size-2, cell_size-2), border_radius=6)

        # Draw white border around the board
        pygame.draw.rect(
            screen,
            (255, 255, 255),
            (board_left - 4, board_top - 4, board_size + 8, board_size + 8),
            width=6,
            border_radius=12
        )

        if selected is not None:
            # Use selected_relative_pos to offset the block drawing
            offset_x = mouse_x - selected_relative_pos[0] if selected_relative_pos else mouse_x
            offset_y = mouse_y - selected_relative_pos[1] if selected_relative_pos else mouse_y
            cell_x, cell_y = convert_from_pygame(offset_x, offset_y, WIDTH, HEIGHT)
            cell_x = floor(cell_x + 0.5)
            cell_y = floor(cell_y + 0.5) # Center of the cell

            if board.check_valid(cell_x, cell_y, selected):
                #draw preview                
                for square in selected.squares:
                    square_x = board_left + (cell_x + square[0]) * cell_size
                    square_y = board_top + (cell_y + square[1]) * cell_size
                    pygame.draw.rect(screen, (80, 80, 80), (square_x, square_y, cell_size-2, cell_size-2), border_radius=6)   
                
                clear_rows, clear_cols = board.evaluate_block(selected, cell_x, cell_y)
                # Draw transparent gray bars for previewing cleared rows/columns
                preview_surface = pygame.Surface((board_size, board_size), pygame.SRCALPHA)
                bar_color = (120, 210, 120, 120)  # RGBA, alpha for transparency

                for row in clear_rows:
                    y = row * cell_size
                    pygame.draw.rect(
                        preview_surface,
                        bar_color,
                        (0, y, board_size, cell_size)
                    )

                for col in clear_cols:
                    x = col * cell_size
                    pygame.draw.rect(
                        preview_surface,
                        bar_color,
                        (x, 0, cell_size, board_size)
                    )

                screen.blit(preview_surface, (board_left, board_top))
            
            draw_selected_block(
                screen,
                selected,
                offset_x,
                offset_y,
                cell_size,
                valid=board.check_valid(cell_x, cell_y, selected)
            )


        draw_hand(screen, blocks, board_size)

        if display_points_timer <= 0:
            if board.is_lost(blocks + [selected]):
                font = pygame.font.Font(None, 74)
                text = font.render("Game Over", True, (255, 0, 0))
                text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
                screen.blit(text, text_rect)
                running = False

        font = pygame.font.Font(None, 48)
        points_text = font.render(f"Points: {points}", True, (255, 255, 255))
        points_rect = points_text.get_rect(center=(WIDTH // 2, 100))
        screen.blit(points_text, points_rect)

        high_score_text = font.render(f"High Score: {high_score}", True, (255, 255, 255))
        high_score_rect = high_score_text.get_rect(topleft=(20, 20))
        screen.blit(high_score_text, high_score_rect)

        if combo > 0 and combo_reset_counter > 0:
            combo_timer_text = font.render(f"Combo Timer: {combo_reset_counter}", True, (255, 255, 0))
            combo_timer_rect = combo_timer_text.get_rect(topright=(WIDTH - 20, 20))
            screen.blit(combo_timer_text, combo_timer_rect)
        
        if display_text_timer > 0: #if combo
            if display_text and display_text_position:
                text_rect = display_text.get_rect(center=display_text_position)
                screen.blit(display_text, text_rect)
                display_text_timer -= 1
                if display_text_timer == 0:
                    display_text = None
                    display_text_position = None
        elif display_points and display_points_timer > 0 and display_points_position: #display points after combo
            points_rect = display_points.get_rect(center=display_points_position)
            screen.blit(display_points, points_rect)
            display_points_timer -= 1
            if display_points_timer == 0:
                display_points = None
                display_points_position = None

        if clear_animation_timer > 0:
            clear_animation_timer -= 1
            progress = clear_animation_timer / 15  # 15 frames total
            bar_length = int(board_size * progress)

            # Draw white bars for cleared rows
            for row in clear_rows:
                y = board_top + row * cell_size + cell_size // 2
                pygame.draw.rect(
                    screen,
                    (255, 255, 255),
                    (
                        board_left + (board_size - bar_length) // 2,
                        y - cell_size // 2,
                        bar_length,
                        cell_size
                    ),
                    border_radius=8
                )

            # Draw white bars for cleared columns
            for col in clear_cols:
                x = board_left + col * cell_size + cell_size // 2
                pygame.draw.rect(
                    screen,
                    (255, 255, 255),
                    (
                        x - cell_size // 2,
                        board_top + (board_size - bar_length) // 2,
                        cell_size,
                        bar_length
                    ),
                    border_radius=8
                )
        pygame.display.flip()

    quit_img = pygame.image.load("sprites/restart.png").convert_alpha()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        # Draw the quit_img below the "Game Over" text
        img_rect = quit_img.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 100))
        screen.blit(quit_img, img_rect)

        # Check for mouse click on the quit_img
        if pygame.mouse.get_pressed()[0]:
            mouse_pos = pygame.mouse.get_pos()
            if img_rect.collidepoint(mouse_pos):
                return True
        
        pygame.display.flip()
        clock.tick(60)

cheats = False
again = True
while again:
    again = main(True, cheats)
pygame.quit()