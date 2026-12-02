import math

# TO-DO Initialize the authorized variable
authorized = False

# TO-DO Prompt user for username/password
username = input("Please enter your username: ")
password = input("Please enter your password: ")

# TO-DO Compare input username and password with authorized users file
file_handle = open("authorized_users.txt", "r")
data = file_handle.readlines()
file_handle.close()

users = []  # list that will hold every user dictionary

for d in data:
    tmp = d.strip().split(",")   # remove newline, then split on commas
    user = {}                     # a NEW dictionary on every loop pass
    user['username'] = tmp[0].strip()
    user['pass'] = tmp[1].strip()
    user['level'] = int(tmp[2].strip())
    users.append(user)

for u in users:
    if u['username'] == username and u['pass'] == password:
        authorized = True

# THEN, if authorized is True, run the code from tilling_the_soil.py
if authorized:

    print('Welcome to the Fertilizer Calculator! I will ask you for the length and width of four rectangular sections. Please enter your measurements in feet (numbers only, please). If you do not have a particular section, simply enter zero (0) for those dimensions! Press ENTER to start!')

    # TO-DO Collect dimensions
    length_front = float(input("What is the length of the front section? "))
    width_front = float(input("What is the width of the front section? "))

    length_rear = float(input("What is the length of the rear section? "))
    width_rear = float(input("What is the width of the rear section? "))

    length_left = float(input("What is the length of the left section? "))
    width_left = float(input("What is the width of the left section? "))

    length_right = float(input("What is the length of the right section? "))
    width_right = float(input("What is the width of the right section? "))

    # TO-DO Calculate areas
    area_front = length_front * width_front
    area_rear = length_rear * width_rear
    area_left = length_left * width_left
    area_right = length_right * width_right

    # TO-DO Total area
    total_area = area_front + area_rear + area_left + area_right

    # TO-DO Calculate the number of bags of fertilizer
    bags_unrounded = total_area / 2000
    bags = math.ceil(bags_unrounded)

    # TO-DO Calculate the cost of fertilizer
    cost_fertilizer = bags * 27

    # TO-DO Calculate labor hours and cost
    hours = math.ceil(total_area / 2500)
    cost_labor = hours * 20

    # TO-DO Total cost
    total_cost = cost_fertilizer + cost_labor

    # TO-DO Calculate the amount of nitrogen and potassium
    nitrogen = bags_unrounded * 1
    potassium = bags_unrounded * 0.125

    # TO-DO Output the results
    print("Total area: " + str(int(total_area)) + " sq. feet")
    print("Cost of fertilizer: $" + format(cost_fertilizer, ".2f"))
    print("Bags of fertilizer required: " + str(bags))
    print("Minimum hours required: " + str(hours))
    print("Cost of labor: $" + format(cost_labor, ".2f"))
    print("Total cost: $" + format(total_cost, ".2f"))
    print("Nitrogen applied to soil: " + format(nitrogen, ".3f") + " pounds")
    print("Potassium applied to soil: " + format(potassium, ".3f") + " pounds")

else:
    print("You have entered invalid credentials, please find your password and start over")