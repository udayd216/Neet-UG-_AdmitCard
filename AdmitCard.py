import base64
import os
import cv2
import oracledb
from csv import writer
from PIL import Image
from selenium import webdriver
from selenium.webdriver.common.by import By
from database_status import ShowDatabaseStatus
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import Select
from CaptchaDecode import ImageToWordModel  # Import ImageToWordModel
from mltu.configs import BaseModelConfigs
from pathlib import Path

script_path = Path(__file__).resolve()
v_process_user  =  script_path.parent.name
#v_process_user  =  "U1"

conn = oracledb.connect(user='RESULT', password='LOCALDEV', dsn='192.168.15.208:1521/orcldev')
cur = conn.cursor()

# Fetch the XPaths from the database
str_EleXpath = "SELECT NAME, PATH FROM NEET_ADMITCARD_ELEMENT_XPATH_25"
cur.execute(str_EleXpath)
res_EleXpath = cur.fetchall()

# Create a dictionary for the elements and their XPaths
xpath_dict = {row[0]: row[1] for row in res_EleXpath}

#Login
def SubmitBtn():
    v_REGNO = driver.find_element(By.NAME, xpath_dict.get("Regno"))    
    v_REGNO.clear()  
    v_REGNO.send_keys(v_APPNO)

    v_Password = driver.find_element(By.NAME,xpath_dict.get("Password"))
    v_Password.clear()
    v_Password.send_keys(v_PASSWORD)
    
    Captchaimg = driver.find_element(By.ID, "ctl00_ContentPlaceHolder1_captchaimage")
    Captchaimg.screenshot('Screenshotcaptcha.png')

    # Load model configurations
    configs = BaseModelConfigs.load("Models/02_captcha_to_text/202503051517/configs.yaml")
    model = ImageToWordModel(model_path=configs.model_path, char_list=configs.vocab)

    image = cv2.imread('Screenshotcaptcha.png')
    prediction_text = model.predict(image)

    v_Captcha = driver.find_element(By.NAME, xpath_dict.get("Captcha"))      
    v_Captcha.send_keys(prediction_text)
    
    #Button press
    Submit_button = driver.find_element(By.NAME, xpath_dict.get("SubmitBtn"))
    driver.execute_script("arguments[0].click();", Submit_button)
    
def Xpath_Elements_Data():
    o_RollNumber	= driver.find_element(By.ID, xpath_dict.get("RollNumber")).text
    o_ApplicationNumber	= driver.find_element(By.ID, xpath_dict.get("ApplicationNumber")).text 
    o_CandidateName	= driver.find_element(By.ID, xpath_dict.get("CandidateName")).text.replace("'","") 
    o_FatherName =	driver.find_element(By.ID, xpath_dict.get("FatherName")).text.replace("'","") 
    o_Gender =	driver.find_element(By.ID, xpath_dict.get("Gender")).text 
    o_Dob =	driver.find_element(By.ID, xpath_dict.get("Dob")).text 
    o_Category = driver.find_element(By.ID, xpath_dict.get("Category")).text 
    o_StateofEligibility =	driver.find_element(By.ID, xpath_dict.get("StateofEligibility")).text 
    o_Pwd =	driver.find_element(By.ID, xpath_dict.get("Pwd")).text 
    o_ScribeRequired = driver.find_element(By.ID, xpath_dict.get("ScribeRequired")).text.replace("'","")
    o_Authentication  = driver.find_element(By.ID, xpath_dict.get("Authentication")).text
    o_TypeofDisability = driver.find_element(By.ID, xpath_dict.get("TypeofDisability")).text	
    o_Medium = driver.find_element(By.ID, xpath_dict.get("Medium")).text	
    o_DateofExamination = driver.find_element(By.ID, xpath_dict.get("DateofExamination")).text	
    o_ReportingTime	= driver.find_element(By.ID, xpath_dict.get("ReportingTime")).text	
    o_GateClosingTime = driver.find_element(By.ID, xpath_dict.get("GateClosingTime")).text	
    o_TimingofExamination = driver.find_element(By.ID, xpath_dict.get("TimingofExamination")).text	
    o_TestCentreNumber = driver.find_element(By.ID, xpath_dict.get("TestCentreNumber")).text 
    o_TestCentreName = driver.find_element(By.ID, xpath_dict.get("TestCentreName")).text.replace("'","")
    o_TestCentreAddress = driver.find_element(By.ID, xpath_dict.get("TestCentreAddress")).text.replace("'","")
    
    # Folder where you want to save the image
    os.makedirs("photos", exist_ok=True)
    o_Photo = driver.find_element(By.ID, xpath_dict.get("Photo")).get_attribute('src')

    # Ensure the string is Base64
    if o_Photo.startswith("data:image"):
        header, encoded = o_Photo.split(",", 1)
    else:
        raise ValueError("Image src does not contain base64 data.")

    # Decode the base64 string
    image_data = base64.b64decode(encoded)

    # Create a unique filename (optional: use ID, timestamp, etc.)
    filename = ""+ str(o_ApplicationNumber) + ".jpg"
    file_path = os.path.join("photos", filename)

    # Save the file
    with open(file_path, "wb") as f:
        f.write(image_data)

    # Folder where you want to save the image
    os.makedirs("Signature", exist_ok=True)
    o_Sign = driver.find_element(By.ID, xpath_dict.get("Sign")).get_attribute('src')

    # Ensure the string is Base64
    if o_Sign.startswith("data:image"):
        header, encoded = o_Sign.split(",", 1)
    else:
        raise ValueError("Image src does not contain base64 data.")

    # Decode the base64 string
    image_data = base64.b64decode(encoded)

    # Create a unique filename (optional: use ID, timestamp, etc.)
    filename = "" + str(o_ApplicationNumber) + ".jpg"
    file_path = os.path.join("Signature", filename)

    # Save the file
    with open(file_path, "wb") as f:
        f.write(image_data)

    insert_stu_dtls = "INSERT INTO O_NEET_UG_ADMIT_CARD_25 (ROLLNO, APPLICATION_NO, CANDIDATE_NAME, FATHER_NAME, GENDER, DOB, CATEGORY, SATE_OF_ELIGIBILITY, PERSON_WITH_DISABILITY, \
    SCRIBE, AUTHENTICATION, DISABILITY_TYPE, QUES_MEDIUM, EXAM_DATE, CENTRE_REPORTING_TIME, GATE_CLOSE_TIME, TEST_TIMING, TEST_CENTRE_NO, TEST_CENTRE_NAME, TEST_CENTRE_ADDRESS, STATUS, PROCESS_USER) \
    VALUES ('" + str(o_RollNumber) + "', '" + str(o_ApplicationNumber) + "', '" + str(o_CandidateName) + "', '" + str(o_FatherName) + "', '" + str(o_Gender) + "', '" + str(o_Dob) + "', \
    '" + str(o_Category) + "', '" + str(o_StateofEligibility) + "', '" + str(o_Pwd) + "', '" + str(o_ScribeRequired) + "', '" + str(o_Authentication) + "', '" + str(o_TypeofDisability) + "', '" + str(o_Medium) + "', '" + str(o_DateofExamination) + "', '" + str(o_ReportingTime) + "', \
    '" + str(o_GateClosingTime) + "', '" + str(o_TimingofExamination) + "', '" + str(o_TestCentreNumber) + "', '" + str(o_TestCentreName) + "', '" + str(o_TestCentreAddress) + "', 'D','" + str(v_process_user) + "')"      
    cur.execute(insert_stu_dtls) # Execute an INSERT statement

    update_Status = "UPDATE I_NEET_UG_ADMITCARD_25  SET PROCESS_STATUS = 'DONE', PROCESS_USER ='"+str(v_process_user)+"' WHERE APPNO = '"+ str(v_APPNO) +"'"
    cur.execute(update_Status)
    conn.commit()

#---------------Data Slots--------------------------------
str_dataslot = "SELECT PROCESS_USER, START_VAL, END_VAL FROM DATASLOTS_VAL_USER WHERE PROCESS_USER = '"+v_process_user+"'"
cur.execute(str_dataslot)
res_dataslot = cur.fetchall()

start_sno = res_dataslot[0][1]
end_sno = res_dataslot[0][2]

Sno = start_sno
#---------------------------------- End ---------------------------

str_Jeeappno = "SELECT SNO, APPNO, PASSWORD, ADMNO, BRANCH FROM I_NEET_UG_ADMITCARD_25 WHERE PROCESS_STATUS = 'P' AND SNO >= '"+str(start_sno)+"' AND  SNO <='"+str(end_sno)+"' ORDER BY SNO"
cur.execute(str_Jeeappno)
res = cur.fetchall()

for row in res:
    v_APPNO = row[1]
    v_PASSWORD = row[2]
    v_Admno = row[3]
    v_Branch = row[4]
    successful_login = False 

    # Create an instance of the class
    db_status = ShowDatabaseStatus(cur)
    db_status.get_status()

    try: 
        driver = webdriver.Chrome()
        driver.maximize_window() 
        driver.get("https://examinationservices.nic.in/neet2025/DownloadAdmitCard/LoginPWDNeet.aspx?enc=Ei4cajBkK1gZSfgr53ImFcFR+natXIEjJ1rCf6DMgOr/hcv4rs34T5gNmvCx/R+a")
    
        SubmitBtn()

        i = 1
        try:
            v_Captcha = driver.find_element(By.ID, xpath_dict.get("CaptchaError")).text 
        except:
            v_Captcha = ""     

        if v_Captcha == "CAPTCHA did not match.Please enter correct CAPTCHA.":
            while i <= 100:       
                SubmitBtn()  

                try:
                    v_Captcha = driver.find_element(By.ID, xpath_dict.get("CaptchaError")).text 
                except:
                    v_Captcha = ""
                
                if v_Captcha =='Invalid Application No or Password.\nIf your input details are correct then your admit card has not been generated as your exam schedule is yet to be finalized by NTA. Admit Card to be released in due course. For more details, please refer to public notice uploaded on website or contact NTA.':
                    update_Status = "UPDATE I_NEET_UG_ADMITCARD_25  SET PROCESS_STATUS = 'INVALID', CREATEDDATE = SYSDATE, PROCESS_USER ='"+str(v_process_user)+"' WHERE APPNO = '"+ str(v_APPNO) +"'"
                    cur.execute(update_Status)
                    conn.commit()
                    login_successful = True
                    driver.quit()
                    break
                elif v_Captcha == 'Your Admit Card has not been generated because the examination fee for this application has not been paid or the payment status is incomplete.':
                    update_Status = "UPDATE I_NEET_UG_ADMITCARD_25  SET PROCESS_STATUS = 'NOT GENERATED', CREATEDDATE = SYSDATE, PROCESS_USER ='"+str(v_process_user)+"' WHERE APPNO = '"+ str(v_APPNO) +"'"
                    cur.execute(update_Status)
                    conn.commit()
                    login_successful = True
                    driver.quit()
                    break
                else:
                    Xpath_Elements_Data()
                    login_successful = True
                    driver.quit()
                    break            
        elif v_Captcha =='Invalid Application No or Password.\nIf your input details are correct then your admit card has not been generated as your exam schedule is yet to be finalized by NTA. Admit Card to be released in due course. For more details, please refer to public notice uploaded on website or contact NTA.':
            update_Status = "UPDATE I_NEET_UG_ADMITCARD_25  SET PROCESS_STATUS = 'INVALID', CREATEDDATE = SYSDATE, PROCESS_USER ='"+str(v_process_user)+"' WHERE APPNO = '"+ str(v_APPNO) +"'"
            cur.execute(update_Status)
            conn.commit()
            login_successful = True
            driver.quit()
        elif v_Captcha == 'Your Admit Card has not been generated because the examination fee for this application has not been paid or the payment status is incomplete.':
            update_Status = "UPDATE I_NEET_UG_ADMITCARD_25  SET PROCESS_STATUS = 'NOT GENERATED', CREATEDDATE = SYSDATE, PROCESS_USER ='"+str(v_process_user)+"' WHERE APPNO = '"+ str(v_APPNO) +"'"
            cur.execute(update_Status)
            conn.commit()
            login_successful = True
            driver.quit()
            break
        else:
            Xpath_Elements_Data()
            login_successful = True
            driver.quit()

    except:
        try:
            Xpath_Elements_Data()
            login_successful = True
            driver.quit()
        except:
            update_Status = "UPDATE I_NEET_UG_ADMITCARD_25  SET PROCESS_STATUS = 'NA', CREATEDDATE = SYSDATE, PROCESS_USER ='"+str(v_process_user)+"' WHERE APPNO = '"+ str(v_APPNO) +"'"
            cur.execute(update_Status)
            conn.commit()
            login_successful = True
            driver.quit()
