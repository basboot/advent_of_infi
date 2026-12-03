from copy import deepcopy
import numpy as np

# Real = x, Imag = y
LEFT, RIGHT = -1j, 1j

grid = []
with open("year2026.txt") as f:
    for l in f.readlines():
        grid.append(list(l.rstrip()))

assert len(grid) == len(grid[0]), "No square grid"
grid_size = len(grid)

def move(l_spin, r_spin, position, direction, grid):
    new_position = position + direction

    # outside box?
    if new_position.real < 0:
        if new_position.imag < grid_size // 2:
            return position, direction * RIGHT
        else:
            return position, direction * LEFT
    if new_position.imag < 0:
        return position, direction * RIGHT
    if new_position.imag >= grid_size:
        return position, direction * LEFT
    if new_position.real >= grid_size:
        return new_position, direction

    # need to turn?
    new_direction = direction
    v = grid[int(new_position.imag)][int(new_position.real)]
    match v:
        case "/":
            new_direction = direction.imag * -1 + direction.real * -1j
        case "\\":
            new_direction = direction.imag * 1 + direction.real * 1j
        case ".":
            new_direction = direction
        case "+":
            new_direction = direction * np.sign(l_spin - r_spin) * RIGHT
            # correct direction when going straight
            if new_direction == 0:
                new_direction = direction

    # clear 'objects'
    grid[int(new_position.imag)][int(new_position.real)] = "."

    return new_position, new_direction

# init particle
l_spin, r_spin, energy, position, direction = 1, 1, 0, -1, 1

# copy grid, so we can resore after destroying it
new_grid = deepcopy(grid)

i = 0

# l_spin, r_spin and y pos determine path, keep track of iteration number and energy for reduction of iterations
history = {(1, 1, 0): (0, 0)}

c = 0
while True:
    c+= 1
    new_position, new_direction = move(l_spin, r_spin, position, direction, new_grid)
    if new_direction != direction: # only change spin when turned
        if direction * LEFT == new_direction:
            l_spin = l_spin % 23 + 1
        else:
            r_spin = r_spin % 23 + 1

    if new_position.real >= grid_size:
        i += 1
        energy = (energy + l_spin * r_spin) % 94905947
        new_position = -1 + new_position.imag * 1j
        new_grid = deepcopy(grid) # restore grid

        if i == 10:
            print(f"Part 1: i = {i} y = {new_position.imag} l = {l_spin} r = {r_spin} e = {energy}")

        state = (l_spin, r_spin, int(new_position.imag))
        if state in history:
            print(f"Period found: iteration {i} starts with same spin and position as {history[state][0]}")

            period_start_i = history[state][0]
            period_len = i - period_start_i
            period_energy = energy - history[state][1]

            n = 1000000000000000
            n_periods = (n - period_start_i) // period_len
            reduced_i = period_start_i + ((n - period_start_i) % period_len)

            total_energy = n_periods * period_energy

            for it, en in history.values():
                if it == reduced_i:
                    total_energy += en
                    break

            total_energy %= 94905947

            print(f"Part 2: Energy for iteration {n} (== it {reduced_i} + {n_periods} periods) = {total_energy}")
            exit()

        history[state] = (i, energy)

    position, direction = new_position, new_direction



            

