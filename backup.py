
from rich import print 
from dataclasses import dataclass, asdict, fields
from parsel import Selector

import argparse # To create a CLI
import pandas as pd
import csv

from typing import Optional
from playwright.sync_api import sync_playwright



@dataclass
class Contacts:
	Bussiness_name: Optional[str]= None
	Location:Optional[str]= None
	Phonenumber: Optional[str]= None
	Website_url: Optional[str]= None
	Reviews: Optional[str]= None
	Opens_at: Optional[str]= None


def get_response(url, page, search_for):

	try:
		page.goto(url,timeout=60000)
		page.wait_for_timeout(3000)

		handle_google_consent(page)

		page.fill('//input[@class="UGojuc fontBodyMedium EmSKud lpggsf "]', search_for)
		page.wait_for_timeout(3000)
	
		page.keyboard.press('Enter')
		page.wait_for_timeout(5000)

		return get_listings(page)

	except Exception as e:
		print('Error Getting Response:', e)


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


def dataframe(results):
	return pd.json_normalize(result for result in results)


def send_request(url, page):
	try:
		page.goto(url,timeout=60000)
		page.wait_for_timeout(5000)

		html= page.content()
		if html:
			print('200')
		else:
			print('Bad request!')


	except Exception as e:
		print(f'Error Sending request!')


def get_cpa_email(page):
	pass
	# try:
	# 	if page.


def save_to_csv(results, filename):
	dataframe(results).to_csv(f'{filename}.csv', index=False)
	print(f'{filename} has been created successfully.')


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


def get_listings(page):
	"""
    Extracts phone numbers and website URLs from a list of business listings on a web page.

    The function scrolls through the page, dynamically loading more listings as needed. 
    For each new listing, it extracts the phone number and website URL (if available) 
    and appends them to the results list. It stops scrolling when no new listings are found 
    or the end of the listings is reached.

    Args:
        page: A Playwright Page object representing the browser page to scrape.

    Returns:
        list: A list of dictionaries containing extracted phone numbers and website URLs. 
              Example:
              [
                  {"Phonenumber": "+1 123-456-7890"},
                  {"Link": "https://example.com"}
              ]
    """
	
	results = []
	seen_prospects = set()

	page.hover('(//a[@class="hfpxzc"])[1]')
	end= page.locator('//span[@class="HlvSq"]')
	previous_count = 0 
	stable_rounds = 0
	processed_count= 0
	max_stable_rounds = 4
	max_listings = 5
	
	while True:
		try:
			# current_count = page.locator(listing_selector).count()
			# print(f"Total Scraped: {current_count}")

			# if page.locator(end_selector).count() > 0:
			# 	print("Reached the last listing card.")
			# 	break

			# if current_count > previous_count:
			# 	previous_count = current_count
			# 	stable_rounds = 0
			# else:
			# 	stable_rounds += 1

			# if stable_rounds >= max_stable_rounds:
			# 	print("Listings stopped increasing. Assuming scrape is complete.")
			# 	break

			# page.mouse.wheel(0, 10000)
			# page.wait_for_timeout(2000)

	
			if page.locator('(//a[@class="hfpxzc"])[1]'):
				listings= page.locator('(//a[@class="hfpxzc"])').all()
				current_count = len(listings) 

			if current_count > previous_count:
				previous_count = current_count
				stable_rounds = 0
			else:
				stable_rounds += 1

			if stable_rounds >= max_stable_rounds:
				print("Listings stopped increasing. Assuming scrape is complete.")
				break

			page.mouse.wheel(0, 10000)
			page.wait_for_timeout(3000)
			print(f'Total Scraped: {current_count}')

			# listings = listing_selector
			for i in range(processed_count, current_count):

				if len(results) >= max_listings:
					break
				
				listing= listings[i]
				page.wait_for_timeout(3000)

				print("Processing listing", i)

				try:
					business_name= listing.locator('xpath=.//div[@class="qBF1Pd fontHeadlineSmall "]').inner_text()
				except:
					business_name= None

				try:		
					location= listing.locator('xpath=//div[@class="UaQhfb fontBodyMedium"]/div[@class="W4Efsd"]/div//span[@class="google-symbols"]/following::span[position()=3]').inner_text()
				except:
					location= None

				try:
					phone_number= listing.locator('xpath=//span[@class="UsdlK"]').inner_text()
				except:
					phone_number=None

				try:
					website_url= listing.locator('xpath=//a[@class="lcr4fd S9kvJb "]').get_attribute("href")
				except:
					website_url= None

				try:
					reviews= listing.locator('xpath=//span[@class="ZkP5Je"]').get_attribute("aria-label")
				except:
					reviews= None

				try:
					opens_at= listing.locator('xpath=//span[contains(text(), "Opens")]').inner_text()
				except:
					opens_at= None

				key = (business_name, location, phone_number, website_url,reviews,opens_at)
				if key not in seen_prospects:
					seen_prospects.add(key)
					results.append(asdict(Contacts(
			            Bussiness_name=business_name,
			            Location=location,
			            Phonenumber=phone_number,
			            Website_url=website_url,
			            Reviews=reviews,
			            Opens_at=opens_at
			        )))
					print(f'✅ Added: {business_name}')

				# else:
				# 	print('Duplicate or missing phone number.')
			
			if len(results) >= max_listings:
				print("Reached testing limit of 5 listings.")
				break

			processed_count = current_count
			previous_count = current_count

		except Exception as e:
			print(f'Error Getting Googlemap listings: {e}')
			break
	print(results)
	if result != []:
		save_to_csv(results, 'clinics_Contacts')
	return results


def main(search_for):
  with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
	    user_data_dir="./playwright_profile",
	    headless=False,
		)

    page = context.new_page()
    url = 'https://www.google.com/maps'
    resp = get_response(url, page, search_for)
    # input(">>>")
    context.close()
    return resp


if __name__== '__main__':
	# Command-line argument parsing
	parser= argparse.ArgumentParser()
	parser.add_argument('-s', '--search', type=str, help='Search query')
	parser.add_argument('-l', '--location', type=str, help='Location to search in')
	args= parser.parse_args()

	# Construct search query
	if args.location and args.search:
		search_for= f'{args.search} in {args.location}'
	else:
		search_for= 'clinics'

	main(search_for)





	

