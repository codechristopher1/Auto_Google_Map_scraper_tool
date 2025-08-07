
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


def get_response(url, page, search_for):
	try:
		page.goto(url,timeout=60000)
		page.wait_for_timeout(5000)

		page.fill('//input[@id="searchboxinput"]', search_for)
		page.wait_for_timeout(3000)
	
		page.keyboard.press('Enter')
		page.wait_for_timeout(5000)

		return get_listings(page)



	except Exception as e:
		print('Error Getting Response:', e)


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
	seen_numbers = set()
	page.hover('(//div[@class="Nv2PK tH5CWc THOPZb "])[1]')
	end= page.locator('//span[@class="HlvSq"]')
	processed_count = 0 
	previous_count = 0
	# max_listings_to_scrape = 4
	
	while True:
		try:
			page.mouse.wheel(0, 10000)
			page.wait_for_timeout(3000)
	
			if page.locator('//div[@class="Nv2PK tH5CWc THOPZb "]'):
				listings= page.locator('//div[@class="Nv2PK tH5CWc THOPZb "]').all()
				total_listings = len(listings)
				

				if end.count() > 0 and end.inner_text() == "You've reached the end of the list." or total_listings == previous_count:
					print("No new listings Found.")
					break
				print(f'Total Scraped: {total_listings}')

				for i in range(processed_count, total_listings):
					listing= listings[i]
					page.wait_for_timeout(3000)

					try:
						bussiness_name= listing.locator('xpath=//div[@class="qBF1Pd fontHeadlineSmall "]').inner_text()
					except:
						bussiness_name= None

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


					if phone_number and phone_number not in seen_numbers:
						seen_numbers.add(phone_number)
						new_item= Contacts(Bussiness_name=bussiness_name, Location=location, Phonenumber=phone_number, Website_url= website_url)
						results.append(asdict(new_item))
						print(f'✅ Added: {new_item}')

					else:
						print('Duplicate or missing phone number.')
				
				
				processed_count = total_listings
				previous_count = total_listings


		except Exception as e:
			print(f'Error Getting Googlemap listings: {e}')
			
	print(results)
	save_to_csv(results, 'CPA_Contacts')
	return results


def main(search_for):

	with sync_playwright() as p:
		browser= p.chromium.launch(headless=False)
		page= browser.new_page()
		url= 'https://www.google.com/maps'

		resp= get_response(url, page, search_for)
		return resp
		# cpa_web_links= get_links('Contact.csv')
		# print(cpa_web_links)

		# for link in cpa_web_links:
			# resp= send_request(link, page)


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
		search_for= 'certified public accountant in Florida, USA'

	main(search_for)