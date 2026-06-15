import sys
import os
import time
import schedule
import hashlib
import smtplib
from email.message import EmailMessage

# --------------------------------------------------
# Calculate MD5 Checksum
# --------------------------------------------------
def CalculateChecksum(FileName):
    fobj = open(FileName, "rb")

    hobj = hashlib.md5()

    Buffer = fobj.read(1000)
    
    while(len(Buffer) > 0):
        hobj.update(Buffer)
        Buffer = fobj.read(1000)

    return hobj.hexdigest()
# --------------------------------------------------
# Find Duplicate Files
# --------------------------------------------------
def FindDuplicate(DirectoryName):
    if not os.path.exists(DirectoryName):
        print("There is no such directory")
        return {}

    if not os.path.isdir(DirectoryName):
        print("It is not a directory")
        return {}

    Duplicate = {}

    for FolderName, SubFolderName, FileNames in os.walk(DirectoryName):
        for fname in FileNames:
            Path = os.path.join(FolderName, fname)

            try:
                Checksum = CalculateChecksum(Path)

                if Checksum in Duplicate:
                    Duplicate[Checksum].append(Path)
                else:
                    Duplicate[Checksum] = [Path]

            except Exception as e:
                print("Error :", Path, e)

    return Duplicate

# --------------------------------------------------
# Delete Duplicate Files
# --------------------------------------------------
def DeleteDuplicate(Path):
    MyDict = FindDuplicate(Path)

    Result = list(filter(lambda x: len(x) > 1, MyDict.values()))

    DeletedFiles = []

    for value in Result:
        First = True

        for subvalue in value:
            if First:
                First = False
                continue

            try:
                os.remove(subvalue)
                DeletedFiles.append(subvalue)
                print("Deleted file :", subvalue)

            except Exception as e:
                print("Unable to delete :", subvalue)
                print(e)

    print("Total deleted files :", len(DeletedFiles))
    return DeletedFiles


# --------------------------------------------------
# Create Log File
# --------------------------------------------------

def DirctoryScanner(DirName):
    DeletedFiles = DeleteDuplicate(DirName)

    Border = "-"*50
    timestamp = time.ctime()

    Logfilename = "Directory%s.log" %(timestamp)
    Logfilename = Logfilename.replace(" ","_")
    Logfilename = Logfilename.replace(":","_")

    fobj = open(Logfilename,"w")

    fobj.write(Border+"\n")
    fobj.write("This is a log file created by Log Automation\n")
    fobj.write("Time : " + timestamp + "\n")
    fobj.write("This is a Directory Cleaner Script\n")
    fobj.write(Border+"\n")
    if len(DeletedFiles) == 0:
            fobj.write("No duplicate files found\n")
    else:
        for file in DeletedFiles:
                fobj.write(file + "\n")

        fobj.write("\n")
        fobj.write("Total Deleted Files : " +
                   str(len(DeletedFiles)) + "\n")

    print("Log file created :", Logfilename)
    return Logfilename
    
# --------------------------------------------------
# Send Mail
# --------------------------------------------------
def SendingMail(sender,app_password,receiver,subject,body,Logfilename):

    msg = EmailMessage()

    msg["from"] = sender
    msg["To"] = receiver
    msg["subject"] = subject
    msg.set_content(body)

    fobj= open(Logfilename, "rb") 
    file_data = fobj.read()
    file_name = os.path.basename(Logfilename)

    msg.add_attachment(
        file_data,
        maintype="application",
        subtype="octet-stream",
        filename=file_name
    )

    try:
        smtp = smtplib.SMTP_SSL("smtp.gmail.com",465)
        smtp.login(sender,app_password)
        smtp.send_message(msg)
        smtp.quit()
        
    except smtplib.SMTPAuthenticationError:
        print("Authentication failed. Use Gmail App Password.")
        
       
        return

    print("Mail sent successfully")
# sending process with attach log file
def sendReport(DirectoryName):

    logfile=DirctoryScanner(DirectoryName)
    sender = "patiltestsushma@gmail.com"
    app_password = "wnah gkug zhdq onfr"
    receiver = "patiltestmahi@gmail.com"
    subject = "Test Mail from Python Script"
    body = "Jay Ganesh"

    SendingMail(sender,app_password,receiver,
                
                "Automatic System Report",
                "Please find attached system report.",
                logfile
                )

def main():

    Border = "-" * 50

    print(Border)
    print("Directory Automation")
    print(Border)

    if len(sys.argv) != 2:
        print("Invalid Number of arguments")
        print("Please specify the name of directory")
        return
        

    DirectoryName = sys.argv[1]
    sendReport(DirectoryName)
    schedule.every(1).minute.do(
       sendReport,
        DirectoryName
    )

    print("Automation Started...")
    print("Scanning every 1 minute...")
    print("Press Ctrl + C to stop")

    while True:
        schedule.run_pending()
        time.sleep(1)
    print(Border)
    print("-------- Directory Automation ---------")
    print(Border)

if __name__ == "__main__":
    main()