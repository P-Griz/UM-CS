

import random


class WanderingMonster:
    """Represent one monster independently of the map display."""

    def __init__(self, x, y, monster_type, color, hp):
        """Create a monster with grid position, type, RGB color, and HP.

        Args:
            x (int): Horizontal coordinate.
            y (int): Vertical coordinate.
            monster_type (str): Goblin, Wolf, or Troll.
            color (tuple or list): Three RGB integers from 0 to 255.
            hp (int): Positive health.

        Returns:
            None.
        """
        if type(x) is not int or type(y) is not int or x < 0 or y < 0:
            raise ValueError("Coordinates must be nonnegative integers.")
        if monster_type not in ["Goblin", "Wolf", "Troll"]:
            raise ValueError("Unknown monster type.")
        if type(hp) is not int or hp <= 0:
            raise ValueError("Monster HP must be a positive integer.")
        if not isinstance(color, (list, tuple)) or len(color) != 3:
            raise ValueError("Color must have three components.")
        for component in color:
            if type(component) is not int or not 0 <= component <= 255:
                raise ValueError("Color components must be 0 through 255.")
        self.x = x
        self.y = y
        self.monster_type = monster_type
        self.color = list(color)
        self.hp = hp
        self.power = 2
        self.money = 10

    @classmethod
    def random_spawn(cls, occupied, forbidden, grid_w, grid_h):
        """Return a random monster in an available grid square.

        Args:
            occupied (list): Coordinate pairs occupied by monsters.
            forbidden (list): Coordinate pairs reserved for other uses.
            grid_w (int): Grid width.
            grid_h (int): Grid height.

        Returns:
            WanderingMonster: New monster. Raises ValueError if full.
        """
        blocked = [tuple(point) for point in occupied + forbidden]
        available = []
        for y in range(grid_h):
            for x in range(grid_w):
                if (x, y) not in blocked:
                    available.append((x, y))
        if not available:
            raise ValueError("No free square for a monster.")
        x, y = random.choice(available)
        kind = random.choice(["Goblin", "Wolf", "Troll"])
        if kind == "Goblin":
            hp, power, money = (random.randint(8, 12),
                                random.randint(1, 3), random.randint(8, 15))
            color = [70, 180, 70]
        elif kind == "Wolf":
            hp, power, money = (random.randint(12, 18),
                                random.randint(2, 4), random.randint(12, 22))
            color = [160, 160, 160]
        else:
            hp, power, money = (random.randint(20, 28),
                                random.randint(3, 5), random.randint(25, 40))
            color = [180, 80, 50]
        monster = cls(x, y, kind, color, hp)
        monster.power = power
        monster.money = money
        return monster

    @classmethod
    def from_dict(cls, data):
        """Reconstruct a monster from a JSON-friendly dictionary.

        Args:
            data (dict): Fields written by to_dict.

        Returns:
            WanderingMonster: Reconstructed monster with saved stats.
        """
        if not isinstance(data, dict):
            raise ValueError("Monster data must be a dictionary.")
        monster = cls(data["x"], data["y"], data["monster_type"],
                      data["color"], data["hp"])
        for field in ["power", "money"]:
            if type(data[field]) is not int or data[field] < 0:
                raise ValueError("Invalid monster stat.")
        monster.power = data["power"]
        monster.money = data["money"]
        return monster

    def to_dict(self):
        """Return a new dictionary of JSON-safe monster fields."""
        return {"x": self.x, "y": self.y,
                "monster_type": self.monster_type,
                "color": list(self.color), "hp": self.hp,
                "power": self.power, "money": self.money}

    def move(self, occupied, forbidden, grid_w, grid_h):
        """Attempt one random step; stay put when the step is blocked.

        Args:
            occupied (list): Other monsters' coordinate pairs.
            forbidden (list): Player and town coordinate pairs.
            grid_w (int): Grid width.
            grid_h (int): Grid height.

        Returns:
            None. Updates this monster's coordinates in place.
        """
        dx, dy = random.choice([(0, -1), (0, 1), (-1, 0), (1, 0)])
        next_x, next_y = self.x + dx, self.y + dy
        blocked = [tuple(point) for point in occupied + forbidden]
        if (0 <= next_x < grid_w and 0 <= next_y < grid_h
                and (next_x, next_y) not in blocked):
            self.x, self.y = next_x, next_y
