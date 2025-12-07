import os
import hashlib
from tkinter import filedialog

SPLIT_MARKER = b"\n<fVault2SpLiT>\n"
ROT_SIZE = 150

def encrypt_byte(byte, key): #encrypt a single byte
    byte += key
    while byte > 255:
        byte = byte - 256
    while byte < 0:
        byte += 256
    return byte

def decrypt_byte(byte, key):
    byte -= key     # shift left instead of right
    while byte > 255:
        byte = byte - 256
    while byte < 0:
        byte += 256
    return byte

def encrypt_bytes(bytes_list, keyString, depth):
    num = int(hashlib.sha256(keyString.encode()).hexdigest(), 16)
    key1 = []
    key2 = []
    key3 = []
    for i in range(0, depth):
        key1.append(num % (i+5))
        key2.append(num % (2*i+4))
        key3.append(num % (3*i+1))
        
    output = []
    for byte in bytes_list:
        for i in range(depth-2, -1, -1):
            key1[i] += key1[i+1]
            key2[i] += key2[i+1]
            key3[i] += key3[i+1]
            key1[i] = key1[i] % ROT_SIZE
            key2[i] = key2[i] % ROT_SIZE
            key3[i] = key3[i] % ROT_SIZE
        
        byte = encrypt_byte(byte, key1[0] + key2[0] + key3[0])
        output.append(byte)
    return bytes(output)




def decrypt_bytes(bytes_list, keyString, depth, rotSize):
    num = int(hashlib.sha256(keyString.encode()).hexdigest(), 16)
    key1 = []
    key2 = []
    key3 = []
    for i in range(0, depth):
        key1.append(num % (i+5))
        key2.append(num % (2*i+4))
        key3.append(num % (3*i+1))
        
    output = []
    for byte in bytes_list:
        for i in range(depth-2, -1, -1):
            key1[i] += key1[i+1]
            key2[i] += key2[i+1]
            key3[i] += key3[i+1]
            key1[i] = key1[i] % rotSize
            key2[i] = key2[i] % rotSize
            key3[i] = key3[i] % rotSize
        
        byte = decrypt_byte(byte, key1[0] + key2[0] + key3[0])
        output.append(byte)
    return bytes(output)


def verification_string(keyString):
    return hashlib.sha256((keyString + "qwertySALTcool4321").encode()).hexdigest()

def encrypt_file(path, keyString, depth):
    file = open(path, "rb")
    data = file.read()
    file.close()
    data += SPLIT_MARKER + verification_string(keyString).encode()
    data = str(depth).encode() + SPLIT_MARKER + str(ROT_SIZE).encode() + SPLIT_MARKER + encrypt_bytes(data, keyString, depth)
    file = open(path, "wb")
    file.write(data)
    file.close()
    os.rename(path, path + ".encrypted2")

def decrypt_file(path, keyString):
    try:
        file = open(path, "rb")
        data = file.read()
        file.close()
        data = data.split(SPLIT_MARKER)
        depth = int(data[0].decode('utf-8'))
        rotSize = int(data[1].decode('utf-8'))
        
        data = decrypt_bytes(data[2], keyString, depth, rotSize)
        data = data.split(SPLIT_MARKER)
        verifString = data[1].decode("utf-8")

        if verifString == verification_string(keyString):
            file = open(path, "wb")
            file.write(data[0])
            file.close()
            os.rename(path, path[:-11])
            return True
        return False
    except:
        return False





def get_files_in_folder(path, decrypt = False):
    if path.endswith("/") == False:
        path += "/"
    
    l = os.listdir(path)
    try: l.remove(".DS_Store") # file added by MacOS to every folder
    except: pass

    files = []
    for file in l:
        if os.path.isfile(path+file):
            if (file.endswith(".encrypted2") and decrypt):
                files.append(path+file)
            if (file.endswith(".encrypted2") == False and decrypt == False):
                files.append(path+file)
        
        elif os.path.isdir(path+file+"/"):
            files.extend(get_files_in_folder(path+file, decrypt))

    return files


def encrypt_list(files, keyString, depth):
    files = sorted(files)

    i = 0
    for file in files:
        i += 1
        if file.endswith(".encrypted2") == False:
            print("encrypting (" + str(i) + " of " + str(len(files))+ ") : " + file)
            encrypt_file(file, keyString, depth)
    print()
    print("Encryption Operation Complete")

def decrypt_list(files, keyString):
    files = sorted(files)

    i = 0
    for file in files:
        i += 1
        print("decrypting (" + str(i) + " of " + str(len(files))+ ") : " + file, end=" ... ")
        if decrypt_file(file, keyString):
            print("success")
        else: print("failed")
    print()
    print("Decryption Operation Complete")
    



running = True
while running:
    print()
    print()
    print()
    print("Choose an option by entering the corresponding number:")
    print(" 1. Encrypt full folder contents")
    print(" 2. Decrypt full folder contents")
    print(" 3. Encrypt select files")
    print(" 4. Decrypt select files")
    opt = input()
    print()
    print()




    if opt == "1":
        files = get_files_in_folder(filedialog.askdirectory(initialdir = __file__))

        print("Choose an encryption depth value.")
        print("Smaller numbers will result in faster encryption and decryption times.")
        print("Bigger numbers will result in more secure encryption.")
        print("Recommended value: 80")
        print("Minimum value: 5")
        depth = input("Enter here: ")
        print()
        try: depth = int(depth)
        except:
            depth = 80
            print("You entered an invalid input. The default value of 80 will be used")
        if depth < 5:
            depth = 80
            print("You entered an invalid input. The default value of 80 will be used")
            
        print()
        print("Choose a password. You will need this password to recover your files. If you forget this password, your files will be permanently lost.")
        password = input("Enter here: ")
        
        confirm = input("Enter 'YES' to confirm: ")
        for i in range(50): print()
        if confirm == "YES":
            encrypt_list(files, password, depth)
        else:
            print("Operation Cancelled")

    if opt == "2":
        files = get_files_in_folder(filedialog.askdirectory(initialdir = __file__), True)

        print("Enter the password you created when encrypting your files")
        print("If you used different passwords for different files, enter one of the passwords now, then return here and enter the other one. Only files with the current password will succeed, the other files will 'fail'.")
        password = input("Enter here: ")
        for i in range(50): print()
        decrypt_list(files, password)

    if opt == "3":
        files = filedialog.askopenfilenames(initialdir = __file__)

        print("Choose an encryption depth value.")
        print("Smaller numbers will result in faster encryption and decryption times.")
        print("Bigger numbers will result in more secure encryption.")
        print("Recommended value: 80")
        print("Minimum value: 5")
        depth = input("Enter here: ")
        print()
        try: depth = int(depth)
        except:
            depth = 80
            print("You entered an invalid input. The default value of 80 will be used")
        if depth < 5:
            depth = 80
            print("You entered an invalid input. The default value of 80 will be used")
            
        print()
        print("Choose a password. You will need this password to recover your files. If you forget this password, your files will be permanently lost.")
        password = input("Enter here: ")
        
        confirm = input("Enter 'YES' to confirm: ")
        for i in range(50): print()
        if confirm == "YES":
            encrypt_list(files, password, depth)
        else:
            print("Operation Cancelled")

    if opt == "4":
        files = filedialog.askopenfilenames(initialdir = __file__, filetypes=(("encrypted files", "*.encrypted2"),))

        print("Enter the password you created when encrypting your files")
        print("If you used different passwords for different files, enter one of the passwords now, then return here and enter the other one. Only files with the current password will succeed, the other files will 'fail'.")
        password = input("Enter here: ")
        for i in range(50): print()
        decrypt_list(files, password)




"""
    if opt == "3":
        filenames = filedialog.askopenfilenames(initialdir = __file__, filetypes=(("encrypted files", "*.encrypted2"),))
        print(filenames)

    if opt == "4":
        print(filedialog.askopenfilenames(initialdir = __file__))

    if opt == "5":
        rt = filedialog.askdirectory(initialdir = __file__)
        #print(rt)
        print(get_files_in_folder(rt))

    if opt == "6":
        rt = filedialog.askdirectory(initialdir = __file__)
        #print(rt)
        print(get_files_in_folder(rt, True))
    
"""
