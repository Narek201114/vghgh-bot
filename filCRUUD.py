username = input("Username: ")
password = input("Password: ")

with open("users.txt", "r") as f:
    for line in f:
        user, pw = line.strip().split(",")
        if user == username and pw == password:
            print("Login successful")
            break
    else:
        print("Wrong username or password")