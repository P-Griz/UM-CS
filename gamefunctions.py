

import random


def purchase_item(itemPrice, startingMoney, quantityToPurchase=1):
    """Buy as many requested items as the player can afford.

    Args:
        itemPrice (int): Positive price of one item.
        startingMoney (int): Nonnegative amount of money available.
        quantityToPurchase (int): Nonnegative quantity, defaulting to 1.

    Returns:
        tuple: Quantity purchased and remaining money, both integers.
    """
    if itemPrice <= 0 or startingMoney < 0 or quantityToPurchase < 0:
        raise ValueError("Price must be positive; money and quantity >= 0.")
    quantity = min(quantityToPurchase, startingMoney // itemPrice)
    return quantity, startingMoney - quantity * itemPrice


def new_random_monster():
    """Create one of three monsters with type-dependent random stats.

    Args:
        None.

    Returns:
        dict: Name, description, health, power, and money of a monster.
    """
    monster_type = random.choice(["Goblin", "Wolf", "Troll"])
    if monster_type == "Goblin":
        description = "A goblin blocks the trail with a rusty dagger."
        health = random.randint(8, 12)
        power = random.randint(1, 3)
        money = random.randint(8, 15)
    elif monster_type == "Wolf":
        description = "A hungry wolf steps out from the pine trees."
        health = random.randint(12, 18)
        power = random.randint(2, 4)
        money = random.randint(12, 22)
    else:
        description = "A troll guards a bridge and demands your gold."
        health = random.randint(20, 28)
        power = random.randint(3, 5)
        money = random.randint(25, 40)
    return {"name": monster_type, "description": description,
            "health": health, "power": power, "money": money}


print(purchase_item(123, 1000, 3))  # Enough money: (3, 631).
print(purchase_item(123, 201, 3))   # Limited by money: (1, 78).
print(purchase_item(341, 2112))    # Default quantity: (1, 1771).
print(purchase_item(3141, 2112))   # Cannot afford one: (0, 2112).
print(new_random_monster())
print(new_random_monster())
print(new_random_monster())
