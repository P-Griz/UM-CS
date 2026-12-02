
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


def print_welcome(name, width):
    """Print a centered greeting without adding quotation marks.

    Args:
        name (str): Player's name.
        width (int): Minimum width of the printed greeting.

    Returns:
        None.
    """
    print(f"Hello, {name}!".center(width))


def print_shop_menu(item1Name, item1Price, item2Name, item2Price):
    """Print two left-aligned items and right-aligned dollar prices.

    Args:
        item1Name (str): First item name, at most 12 characters.
        item1Price (float): First price, fitting the 8-character field.
        item2Name (str): Second item name, at most 12 characters.
        item2Price (float): Second price, fitting the 8-character field.

    Returns:
        None.
    """
    price1 = f"${item1Price:.2f}"
    price2 = f"${item2Price:.2f}"
    print("/" + "-" * 22 + "\\")
    print(f"| {item1Name:<12}{price1:>8} |")
    print(f"| {item2Name:<12}{price2:>8} |")
    print("\\" + "-" * 22 + "/")


def test_functions():
    """Run predetermined demonstrations without user input."""
    print(purchase_item(123, 1000, 3))  # Enough money: (3, 631).
    print(purchase_item(123, 201, 3))   # Limited by money: (1, 78).
    print(purchase_item(341, 2112))    # Default quantity: (1, 1771).
    print(purchase_item(3141, 2112))   # Cannot afford one: (0, 2112).
    print(new_random_monster())
    print(new_random_monster())
    print(new_random_monster())
    print_welcome("Jeff", 20)
    print_welcome("Audrey", 30)
    print_welcome("Li", 16)
    print_shop_menu("Apple", 31, "Pear", 1.234)
    print_shop_menu("Egg", 0.23, "Bag of Oats", 12.34)
    print_shop_menu("Sword", 20.0, "Sunstone", 15.678)


if __name__ == "__main__":
    test_functions()
