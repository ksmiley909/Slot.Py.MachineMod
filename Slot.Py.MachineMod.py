import random
from decimal import Decimal, InvalidOperation

# -------------------------
# Constants
# -------------------------
MAX_LINES = 3  
MAX_BET = Decimal("10000") 
MIN_BET = Decimal("1")

ROWS = 3
COLS = 3

#Edit 1 - Symbol Density Tuning
#Win rates are impacted indirectly. Symbol count scales up/down 
# -------------------------
# SYMBOL_DENSITY < 1.0  -> Slightly dampens player-favorable outcomes
# SYMBOL_DENSITY > 1.0  -> Slightly amplifies player-favorable outcomes

SYMBOL_DENSITY = 1.5

#Edit 2 - Win Probability Dial 
# -------------------------
LINE_WIN_PROB = 0.18

# Base symbol frequency weights (higher number = symbol appears more often)
base_symbol_weight = {

    "A": 2, #rare value
    "B": 4,
    "C": 6,
    "D": 8 #common value

}

# Winnings Multipliers
symbol_value = {

    "A": 5,
    "B": 4,
    "C": 3,
    "D": 2
}


# Edit 3 Cont. Addition function applies tuning to produce the final symbol distribution for spins
def build_symbol_count(base_weights: dict[str, int], SYMBOL_DENSITY: float) -> dict[str,int]:
    tuned = {}
    for sym, w in base_weights.items():
        tuned_count = int(round(w * SYMBOL_DENSITY))
        tuned[sym] = max(1, tuned_count)
    return tuned

# Create final symbol frequencies via base frequencies & Tunable House Edge Constant
symbol_count = build_symbol_count(base_symbol_weight, SYMBOL_DENSITY)

# -------------------------
# Core game functions
# -------------------------
def check_winnings(columns, lines, bet, values):
    winnings = 0
    winning_lines = []
    for line in range(lines):
        symbol = columns[0][line]
        for column in columns:
            symbol_to_check = column[line]
            if symbol != symbol_to_check:
                break
        else:
            winnings += values[symbol] * bet
            winning_lines.append(line + 1)
            
    return winnings, winning_lines


def get_slot_machine_spin(rows, cols, symbols, lines_played, line_win_prob):

    #Guard
    if rows != 3 or cols != 3:
        raise ValueError("Grid Error")

    # Determine Winning Rows
    win_rows = set()
    for row in range(lines_played):
        if random.random() < line_win_prob:
            win_rows.add(row)

    grid = [[None for _ in range(cols)] for _ in range(rows)]
    used_in_col = [set() for _ in range(cols)]

    # Force winning rows first
    for row in win_rows:
        forbidden = set().union(*used_in_col)
        sym = weighted_choice_from_counts(symbols, exclude=forbidden)

        for col in range(cols):
            grid[row][col] = sym
            used_in_col[col].add(sym)

    #Fill remaining cells
    for row in range(rows):
        if row in win_rows:
            continue

        row_syms = []
        for col in range(cols):
            sym = weighted_choice_from_counts(symbols, exclude=used_in_col[col])
            grid[row][col] = sym
            used_in_col[col].add(sym)
            row_syms.append(sym)

        #  Prevent accidental triplet in alrady played rows
        if row < lines_played and len(set(row_syms)) == 1:
            col = cols - 1
            current = grid[row][col]
            used_in_col[col].remove(current)

            replacement = weighted_choice_from_counts(
                symbols,
                exclude=used_in_col[col] | {current}
            )
            grid[row][col] = replacement
            used_in_col[col].add(replacement)

    # Convert original columns format: columns[col][row]
    columns = []
    for col in range(cols):
        column = [grid[row][col] for row in range(rows)]
        columns.append(column)

    return columns


def weighted_choice_from_counts(symbol_counts: dict[str, int], exclude=set()):
    pool = [(sym, cnt) for sym, cnt in symbol_counts.items() if sym not in exclude and cnt > 0]
    if not pool:
        raise ValueError("No symbols available to choose from (check counts/excludes).")

    total = sum(cnt for _, cnt in pool)
    r = random.randint(1, total)
    running = 0
    for sym, cnt in pool:
        running += cnt
        if r <= running:
            return sym
    return pool[-1][0]


#Edit 4 print now indicates winning lines with an arrow.
def print_slot_machine(columns, winning_lines, near_miss_lines):  
    for row in range(len(columns[0])):           
        row_symbols = [column[row] for column in columns]
        row_text = " | ".join(row_symbols)

        line_num = row + 1
        if line_num in winning_lines:
            marker = "  <<< WIN!"
        elif line_num in near_miss_lines:
            marker = "  >>> SO CLOSE!"
        else:
            marker = ""
    
        print(row_text + marker)

#Edit 5 Return list of "Near Miss" lines
def get_near_miss_lines(columns, lines): 
    near_miss_lines = []
    for line in range(lines):
        row_symbols = [col[line] for col in columns]
        if len(set(row_symbols)) == 2:  
            near_miss_lines.append(line + 1)
    return near_miss_lines

# -------------------------
# User Inputs
# -------------------------  
 
# Edit 6  deposit function now accepts comma and floats.  Exceptions now include typos & nonsense numbers    
def deposit():  
    while True:
        amount = input("What would you like to deposit?  $")
        amount = amount.replace(",", "") 

        try:
            amount = Decimal(amount)
        except InvalidOperation:
            print("\nPlease ener a valid number.")
            continue

        if amount > Decimal("0"):
                return amount.quantize(Decimal("0.01"))
            
        else:
            print("\nAmount must be greater than 0.")

def get_number_of_lines():
    while True:
        lines = input("\nEnter the number of lines to bet on (1-" + str(MAX_LINES) +  ")? ")  
        if lines.isdigit():
            lines = int(lines)
            if 1 <= lines <= MAX_LINES: 
                break
            else: 
                print("\nPlease enter a valid number of lines.")
        else:
            print("\nplease enter 1, 2 or 3.")

    return lines

#Edit 7 Cont.  Bets also may be float and/or comma separated ints
def get_bet():  
        while True:
            amount = input("\nWhat would you like to bet on each line?  $")

            amount = amount.replace(",", "")

            try:
                amount = Decimal(amount)
            except InvalidOperation:
                print("\nPlease enter a valid number.")
                continue

            if MIN_BET <= amount <= MAX_BET:
                return amount.quantize(Decimal("0.01"))
    
            else: 
                print(f"\nAmount must be between ${MIN_BET} - ${MAX_BET:,}") 
        
# -------------------------
# Play
# -------------------------
def spin(balance):
    lines = get_number_of_lines()
    while True:
        bet = get_bet()
        total_bet = bet * lines

        if total_bet > balance:
            print(
                f"You do not have enough to bet that amount. Your current balance is: ${balance:,.2f}")
        else:
            break

    #edit 8 Pause + display bet before spin + opportunity to cancel
    print(
        f"\nYou are betting ${bet:,.2f} on {lines} lines.\nTotal bet is equal to: ${total_bet:,.2f}"
        ) 

    confirm = input("\nPress Enter to spin (or 'q' to cancel)")
    if confirm.lower() == "q":
        return 0


    slots = get_slot_machine_spin(ROWS, COLS, symbol_count, lines, LINE_WIN_PROB)
    winnings, winning_lines = check_winnings(slots, lines, bet, symbol_value)

    near_miss_lines = get_near_miss_lines(slots,lines)
    near_miss_lines = [ln for ln in near_miss_lines if ln not in winning_lines]

    print_slot_machine(slots,winning_lines,near_miss_lines)
    print(f"You won ${winnings:,.2f}")

    if winning_lines:
        if len(winning_lines) == 1: 
            print(f"You won on line: {winning_lines[0]}")
        else:
            lines_text = " & ".join(map(str, winning_lines))
            print(f"You won on lines: {lines_text}")

    return winnings - total_bet


def main():
    balance = deposit()

    while True:
        answer = input("\nPress enter to play (q to quit)")
        if answer.lower() == "q":            
            break
        balance += spin(balance)

    print(f"Your remaining balance is ${balance:,.2f}")

if __name__ == "__main__": 
    main()