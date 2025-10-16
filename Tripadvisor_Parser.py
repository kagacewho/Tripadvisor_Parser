import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time
import random
from fake_useragent import UserAgent
from datetime import datetime
import functools

def logger(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            timestamp = datetime.now().strftime('%H:%M:%S')
            with open('log.csv', 'a', encoding='utf-8') as f:
                f.write(f'{timestamp};{func.__name__};{execution_time:.2f}сек\n')
            print(f'[{timestamp}] {func.__name__} - {execution_time:.2f}сек')
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            timestamp = datetime.now().strftime('%H:%M:%S')
            print(f'[{timestamp}] ERROR {func.__name__} - {execution_time:.2f}сек: {str(e)}')
            raise
    return wrapper

@logger
def pause(min_sec=2, max_sec=5):
    time.sleep(random.uniform(min_sec, max_sec))

@logger
def driverset():
    ua = UserAgent()
    options = uc.ChromeOptions()
    options.add_argument('--incognito')
    options.add_argument('--start-maximized')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--disable-extensions')
    options.add_argument('--disable-infobars')
    options.add_argument(f'user-agent={ua.random}')
    driver = uc.Chrome(options=options, use_subprocess=True)
    return driver

@logger
def typing(element, text):
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(0.1, 0.3))

with open('log.csv', 'w', encoding='utf-8') as f:
    f.write('time;function;duration\n')

driver = driverset()

try:
    city = input("Введите город для поиска ресторанов: ")

    driver.get("https://www.tripadvisor.ru/")
    pause(3, 5)

    restaurantsButton = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Рестораны')]"))
    )
    driver.execute_script("arguments[0].click();", restaurantsButton)
    pause(3, 5)

    search_input = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//*[@id='lithium-root']/main/div[4]/div/div/div[2]/div/form/div[1]/div/div/div/input")))
    
    typing(search_input, city)
    search_input.send_keys(Keys.ENTER)
    pause(5, 7)

    restaurantLinks = []
    cards = driver.find_elements(By.XPATH, "//a[contains(@href, '/Restaurant_Review-')]")
    
    for card in cards:
        href = card.get_attribute('href')
        if href and '#REVIEWS' not in href:
            clean_href = href.split('#')[0]
            if clean_href not in restaurantLinks:
                restaurantLinks.append(clean_href)
        if len(restaurantLinks) >= 10:
            break

    restaurantsData = []
    for idx, link in enumerate(restaurantLinks[:10]):
        driver.get(link)
        pause(3, 5)
        
        try:
            name = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.TAG_NAME, 'h1'))
            ).text
        except:
            name = ''
        
        restaurantsData.append({
            'Название': name,
            'Ссылка': link
        })

    pd.DataFrame(restaurantsData).to_csv('tripadvisor.csv', index=False, encoding='utf-8-sig')
    print(f"Сохранено {len(restaurantsData)} ресторанов")
    
finally:
    driver.quit()
