import json
import random
import string

class Bank:
    database = "data.json"
    data = [] #dummy data
    with open("data.json",'r') as fs:
        data =json.loads(fs.read()) # jab json se data nikalna hota hai. # dump jb json m data daalna hota h



    @classmethod
    def __update(cls):
        with open(cls.database,"w") as fs:
            fs.write(json.dumps(Bank.data))
    @classmethod
    def __generate_account(cls):
        digit = random.choices(string.digits,k=3)
        alpha = random.choices(string.ascii_letters,k=2)
        special = random.choices("!@#$&",k=1)
        all = digit + alpha + special
        random.shuffle(all)
        return "".join(all)

    def CreateAccount(self):
        info = {
            "name" : input("enter your name:"),
            "age"  : int(input("enter your age:")),
            "email": input("enter your email-id:"),
            "Phone": int(input("enter your contact number:")),
            "pin"  : int(input("enter your pin:")),
            "accountNo." : Bank.__generate_account(),
            "balance" : 0
        }
        if info["age"]<=18 or len(str(info["pin"]))!=4:
            print("account can not be created")
        else:
            print("Your bank account created successfully!")

            for key,value in info.items():
                print(f"{key} : {value}")
            Bank.data.append(info)
            Bank.__update()

    def DepositeMoney(self):
        accountno = input("enter your acc number:")
        pin = int(input("enter your pin:"))
        user =[i for i in Bank.data if i["accountNo."]==accountno and i["pin"] == pin]

        if user == []:
            print("User does not exist")
        else:
            amount = int(input("enter ammount to deposit: "))
            if amount>10000 or amount<0:
                print("sorry the amount was too much to deposit")
            else:
                user[0]["balance"] += amount
                Bank.__update()
                print("Amount deposited successfully..")

    def WithdrawMoney(self):
        accountno = input("enter your account no.:")
        pin = int(input("enter your pin:"))
        user = [i for i in Bank.data if i["accountNo."]==accountno and i[pin]==pin ]

        if user == []:
            print("User does not exist")
        else:
            amount = int(input("enter amount to withdraw:"))
            if user == []:
                print("user does not exist")
            else:
                amount = int(input("enter amount to withdraw: "))
                if user[0]["balance"]<amount:
                    print("Insufficient balance")
                else:
                    user[0]["balance"] -= amount
                    Bank.__update()
                    print("amount withdraw successfully")
    def ShowDetails(self):
        accountno = input("enter your account number:")
        pin = int(input("Enter your pin:"))
        user = []
        for i in Bank.data:
            if i["accountNo."]== accountno and i["pin"]==pin:
                user.append(i)
        if user==[]:
            print("no such user exists")
        else:
            for key,value in user[0].items():
                print(f"{key} : {value}")
    def Updatedetails(self):
        accountno = input("enter your account number:")
        pin = int(input("Enter your pin:"))
        user = []
        for i in Bank.data:
            if i["accountNo."]== accountno and i["pin"]==pin:
                user.append(i)
        if user==[]:
            print("no such user exists")
        else:
            print("you cannot change your account number and balance")
            print("Fill the details for change or leave it empty if no change.")

            new_info= {
                "name" : input("enter your new name:"),
                "age" : input("enter your age:"),
                "email" : input("enter your updated email:"),
                "pin" : input("enter your new pin:"),
                "Phone" : input("enter your new contact")
            }
            if new_info["name"]=="":
                new_info["name"] == user[0]["name"]
            if new_info["age"]=="":
                new_info["age"]= user[0]["age"]
            if new_info["pin"]=="":
                new_info["pin"]=user[0]["pin"]
            if new_info["Phone"]=="":
                new_info["Phone"]=user[0]["Phone"]
            new_info["accountNo."]=user[0]["accountNo."]
            new_info["balance"]=user[0]["balance"]

            if type(new_info["age"])==str:
                new_info["age"] = int(new_info["age"])
            if type(new_info["pin"])==str:
                new_info["pin"]= int(new_info["pin"])
            if type(new_info["Phone"])==str:
                new_info["Phone"]=int(new_info["Phone"])

            for i in new_info:
                if new_info[i] == user[0][i]:
                    continue
                else:
                    user[0][i] = new_info[i]
            Bank.__update()
            print("Details Updated succesfully")


    def DeleteUser(self):
        accountno = input("enter your account number:")
        pin = int(input("Enter your pin:"))
        user = []
        for i in Bank.data:
            if i["accountNo."]== accountno and i["pin"]==pin:
                user.append(i)
        if user==[]:
            print("no such user exists")
        else:
            check= input("do you really want to delete your account:")
            if check == "N" or check =="n":
                print("Bypassed")
            else:
                Bank.data.remove(user[0])
                print("user deleted successfully")
                Bank.__update()
    

user = Bank()

print("Press 1 for Creating a new account")
print("Press 2 for depositing amount in bank")
print("Press 3 for withdrawing amount")
print("press 4 for show details")
print("press 5 for updating records ")
print("press 6 for deleting records")

choice = int(input("Enter your choice: "))
if choice == 1:
    user.CreateAccount()
    print(user.data)
if choice == 2:
    user.DepositeMoney()
if choice == 3:
    user.WithdrawMoney()
if choice == 4:
    user.ShowDetails()
if choice == 5:
    user.Updatedetails()
if choice == 6:
    user.DeleteUser()
