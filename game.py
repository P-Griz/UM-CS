
import gamefunctions


def main():
    """Ask for a name and demonstrate each imported function."""
    name = input("What is your name? ").strip() or "Traveler"
    gamefunctions.print_welcome(name, 40)
    gamefunctions.print_shop_menu("Sword", 20, "Sunstone", 15)
    quantity, money = gamefunctions.purchase_item(20, 100, 2)
    print(f"You bought {quantity} swords and have {money} gold left.")
    monster = gamefunctions.new_random_monster()
    print(monster["description"])
    print(f"Health: {monster['health']}, power: {monster['power']}")


if __name__ == "__main__":
    main()
