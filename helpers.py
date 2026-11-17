import re
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
from dataclasses import dataclass
from urllib.parse import urlsplit, urlunsplit

import os
from typing import Optional


@dataclass
class Contacts:
	Bussiness_name: Optional[str]= None
	Location:Optional[str]= None
	Phonenumber: Optional[str]= None
	Website_url: Optional[str]= None
	Ratings: Optional[str]= None
	Reviews: Optional[str]= None
	# Opens_at: Optional[str]= None
	# Opens_at_WAT: Optional[str] = None


STATE_TIMEZONE = {

    # ---------------- USA ---------------- #

    # Eastern
    "NY": "America/New_York",
    "NJ": "America/New_York",
    "PA": "America/New_York",
    "FL": "America/New_York",
    "GA": "America/New_York",
    "SC": "America/New_York",
    "NC": "America/New_York",
    "VA": "America/New_York",
    "WV": "America/New_York",
    "OH": "America/New_York",
    "MI": "America/Detroit",
    "IN": "America/Indiana/Indianapolis",
    "KY": "America/New_York",
    "ME": "America/New_York",
    "VT": "America/New_York",
    "NH": "America/New_York",
    "MA": "America/New_York",
    "CT": "America/New_York",
    "RI": "America/New_York",
    "DE": "America/New_York",
    "MD": "America/New_York",
    "DC": "America/New_York",

    # Central
    "TX": "America/Chicago",
    "IL": "America/Chicago",
    "WI": "America/Chicago",
    "MN": "America/Chicago",
    "IA": "America/Chicago",
    "MO": "America/Chicago",
    "AR": "America/Chicago",
    "LA": "America/Chicago",
    "MS": "America/Chicago",
    "AL": "America/Chicago",
    "OK": "America/Chicago",
    "KS": "America/Chicago",
    "NE": "America/Chicago",
    "SD": "America/Chicago",
    "ND": "America/Chicago",
    "TN": "America/Chicago",

    # Mountain
    "CO": "America/Denver",
    "UT": "America/Denver",
    "NM": "America/Denver",
    "WY": "America/Denver",
    "MT": "America/Denver",
    "ID": "America/Boise",
    "AZ": "America/Phoenix",

    # Pacific
    "CA": "America/Los_Angeles",
    "WA": "America/Los_Angeles",
    "OR": "America/Los_Angeles",
    "NV": "America/Los_Angeles",
    "AK": "America/Anchorage",
    "HI": "Pacific/Honolulu",

    # ---------------- Canada ---------------- #

    "ON": "America/Toronto",
    "QC": "America/Toronto",
    "NB": "America/Moncton",
    "NS": "America/Halifax",
    "PE": "America/Halifax",
    "NL": "America/St_Johns",
    "MB": "America/Winnipeg",
    "SK": "America/Regina",
    "AB": "America/Edmonton",
    "BC": "America/Vancouver",

    # ---------------- Australia ---------------- #

    "NSW": "Australia/Sydney",
    "VIC": "Australia/Melbourne",
    "QLD": "Australia/Brisbane",
    "SA": "Australia/Adelaide",
    "WA_AUS": "Australia/Perth",
    "TAS": "Australia/Hobart",
    "NT": "Australia/Darwin",
    "ACT": "Australia/Canberra",

    # ---------------- New Zealand ---------------- #

    "NZ": "Pacific/Auckland",

    # ---------------- UK ---------------- #

    "UK": "Europe/London",
}

def clean_text(text):
	if not text:
		return None

	text = re.sub(r'[\ue000-\uf8ff]', '', text)
	text = text.replace("\u202f", " ")
	text = text.replace("\n", " ")
	text = text.replace("·", "")
	text = " ".join(text.split())

	return text

def clean_website(url):
	if not url:
	 return None

	parts = urlsplit(url)

	return urlunsplit(
		(
			parts.scheme,
			parts.netloc,
			parts.path,
			"",
			""
		)
	)

def detect_timezone(location):

	if not location:
		return None

	location = location.upper()

	for state, timezone in STATE_TIMEZONE.items():
		if re.search(rf"\b{re.escape(state)}\b", location):
			return timezone

	if "UNITED KINGDOM" in location:
		return "Europe/London"

	if "ENGLAND" in location:
		return "Europe/London"

	if "SCOTLAND" in location:
		return "Europe/London"

	if "WALES" in location:
		return "Europe/London"

	if "AUSTRALIA" in location:
		return "Australia/Sydney"

	if "NEW ZEALAND" in location:
		return "Pacific/Auckland"

	if "CANADA" in location:
		return "America/Toronto"

	return None

def convert_to_wat(opens_at, location):

    if not opens_at:
        return None

    timezone = detect_timezone(location)
    print("timeZone:", timezone)

    if timezone is None:
        return None

    opens_at = opens_at.strip()

    try:

        local_time = datetime.strptime(
            opens_at,
            "%I:%M %p"
        )

    except ValueError:

        return None

    today = datetime.now()

    local_dt = datetime(
        today.year,
        today.month,
        today.day,
        local_time.hour,
        local_time.minute,
        tzinfo=ZoneInfo(timezone)
    )

    wat_dt = local_dt.astimezone(
        ZoneInfo("Africa/Lagos")
    )

    return wat_dt.strftime("%I:%M %p")

def scrape_business_details(page):
	"""
		Scrapes the currently opened Google Maps business details panel.
		Returns a Contacts object or None if the business should be skipped.
	"""
	try:
		business_name= page.locator(
			'xpath=//h1[contains(@class,"DUwDvf")]'
		).inner_text(timeout=5000)
	except TimeoutError:
		business_name= None

	try:		
		location= page.locator(
			'xpath=//button[@data-item-id="address"]//div[contains(@class,"fontBodyMedium")]'
		).inner_text(timeout=5000)
	except TimeoutError:
		location= None

	try:
		phone_number= page.locator(
			'xpath=//button[contains(@data-item-id,"phone")]'
		).inner_text(timeout=5000)
	except TimeoutError:
		phone_number=None

	try:
		website_url= page.locator(
			'xpath=//a[@data-item-id="authority"]'
		).get_attribute("href")
	except TimeoutError:
		website_url= None

	try:
		ratings= page.locator(
			'xpath=//div[contains(@class, "fontDisplayLarge")]'
		).inner_text(timeout=5000)
	except TimeoutError:
		ratings= None

	try:
		reviews= page.locator(
			'xpath=//div[contains(@class, "HHrUdb")]/span'
		).inner_text(timeout=5000)
	except TimeoutError:
		reviews= None

	# try:
	# 	opens_at= page.locator(
	# 		'xpath=//span[contains(@class,"ZDu9vd")]/span/span[2]'
	# 	).inner_text(timeout=5000)
	# except TimeoutError:
	# 	opens_at= None

	business_name = clean_text(business_name)
	location = clean_text(location)
	phone_number = clean_text(phone_number)
	website_url = clean_website(website_url)
	ratings = clean_text(ratings)
	reviews = clean_text(reviews)
	# opens_at = clean_text(opens_at)
	# opens_at_wat = convert_to_wat(opens_at,location)


	# Skip businesses without BOTH phone and website
	if not phone_number or not website_url:
		print(
			f"Contact has no phone number no. & Website. Skipping {business_name}"
		)
		return None

	return Contacts(
		Bussiness_name=business_name,
		Location=location,
		Phonenumber=phone_number,
		Website_url=website_url,
		Ratings=ratings,
		Reviews=reviews,
		# Opens_at=opens_at,
		# Opens_at_WAT=opens_at_wat
	)

def dataframe(results):
	return pd.json_normalize(result for result in results)

def save_to_csv(results, filename):
	dataframe(results).to_csv(f'{filename}.csv', index=False)
	print(f'{filename} has been created successfully.')

def append_to_csv(results, filename):
    full_filename = f'{filename}.csv'
    
    # Check if the file already exists to decide on writing the header
    file_exists = os.path.isfile(full_filename)
    
    # Convert results to DataFrame and append
    pd.DataFrame(results).to_csv(full_filename, mode='a', index=False, header=not file_exists)
    
    print(f'{filename} has been updated successfully.')

def handle_google_consent(page):

  try:
    reject_btn = page.locator('(//span[contains(text(), "Reject all")])[1]')

    if reject_btn.is_visible(timeout=5000):
      reject_btn.click()
      page.wait_for_load_state("networkidle")
      print("Rejected Google cookies.")
  except:
      # Consent page didn't appear
      pass

def get_links(filename):
	try:
		with open(filename, "r", encoding="utf-8") as f:
			data= csv.reader(f)
			weblinks= set()

			next(data, None) 
			# Print each row in the CSV file
			for row in data:
				websites= row[1]
				weblinks.add(websites)

		return weblinks

	except Exception as e:
		print(f'Error Open csv file: {e}')


def get_business_page(url, page):
	try:
		page.goto(url,timeout=60000)
		page.wait_for_timeout(3000)

		try:
			business_data= scrape_business_details(page)
			return business_data
		except Exception as e:
			print('Error scraping Business data:', e)

	except Exception as e:
		print('Error Getting page:', e)

