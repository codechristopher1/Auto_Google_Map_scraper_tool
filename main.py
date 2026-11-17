from rich import print 
from dataclasses import asdict 


import argparse # To create a CLI
from playwright.sync_api import TimeoutError
from playwright.sync_api import sync_playwright

from helpers import save_to_csv
from helpers import append_to_csv
from helpers import get_business_page
from helpers import handle_google_consent
from helpers import scrape_business_details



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

def get_listings(page):
	"""
    Clicks through Google Maps listings, scrapes each business,
    filters out businesses without both a phone number and website,
    and saves the results to a CSV.
  """

	results = []
	seen_prospects = set()

	page.wait_for_selector('//a[@class="hfpxzc"]', timeout=15000)
	previous_count = 0 
	stable_rounds = 0
	processed_count= 0
	max_stable_rounds = 4
	max_listings = 5
	
	while True:
		try:
			
			cards = page.locator('//a[@class="hfpxzc"]')
			current_count = cards.count()

			if current_count == 0:
				print("No listings found.")
				break
	
			print(f"Total Listings Loaded: {current_count}")

     	# Detect when scrolling no longer loads new businesses
			if current_count > previous_count:
				previous_count = current_count
				stable_rounds = 0
			else:
				stable_rounds += 1

			if stable_rounds >= max_stable_rounds:
				print("Listings stopped increasing.")
				break

			print(f"Total Scraped: {current_count}")

			for i in range(processed_count, current_count):
				# if len(results) >= max_listings:
				# 	break

				print(f"Processing listing {i+1}")

				card = cards.nth(i)

				try:
					card.click()
					page.wait_for_timeout(2500)
	
					contact = scrape_business_details(page)
	
					if contact is None:
						continue
	
					key = (
						contact.Bussiness_name,
						contact.Location,
						contact.Phonenumber,
						contact.Website_url,
						contact.Ratings,
						contact.Reviews,
						# contact.Opens_at,
					)

					if key not in seen_prospects:
						seen_prospects.add(key)
						results.append(asdict(contact))
						print(f"✅ Added: {contact.Bussiness_name}")
					else:
						print("Duplicate skipped.")

				except Exception as e:
					print(f"Error processing listing {i}: {e}")

			# if len(results) >= max_listings:
			# 	break

			processed_count = current_count
			previous_count = current_count

			# Scroll to load more listings
			results_panel = page.locator('//div[contains(@role,"feed")]')

			results_panel.evaluate(
				"(element) => element.scrollBy(0, 3000)"
			)

			page.wait_for_timeout(2500)

		except Exception as e:
			print(f'Error Getting Googlemap listings: {e}')
			break

	if results:
		print(f"\nSaving {len(results)} businesses...")
		print(results)
		save_to_csv(results, "Dentist_NY_Contacts")
	else:
		print("No businesses with both phone number and website were found.")

	return results


#Scrape business data page
def main(search_for=None):
	with sync_playwright() as p:
		context = p.chromium.launch_persistent_context(
			user_data_dir="./playwright_profile",
			headless=False,
		)

		page = context.new_page()
		url = 'https://www.google.com/search?q=Signature+Dental+Group&sca_esv=3091aafe0b9f6d1a&biw=1280&bih=598&sxsrf=APpeQnsP8syXgrbXBUK6Xr5EaEa52-oyHQ%3A1783960580593&ei=BBRVaqzmI4fx7_UP8NCYgQw&ved=0ahUKEwis-MuFi9CVAxWH-LsIHXAoJsAQ4dUDCBA&uact=5&oq=Signature+Dental+Group&gs_lp=Egxnd3Mtd2l6LXNlcnAiFlNpZ25hdHVyZSBEZW50YWwgR3JvdXAyCxAAGIAEGIoFGJECMgoQABiABBgUGIcCMgUQABiABDIFEAAYgAQyBRAAGIAEMgUQABiABDIKEAAYgAQYFBiHAjIFEAAYgAQyBRAAGIAEMgsQABiABBiKBRiGA0joAlAAWABwAHgBkAEAmAHGAqABxgKqAQMzLTG4AQPIAQD4AQL4AQGYAgGgAs0CmAMAkgcDMy0xoAeDBrIHAzMtMbgHzQLCBwMyLTHIBwWACAE&sclient=gws-wiz-serp#sv=CAwShwIKBmxjbF9wdhJBCgNwdnESOkNnc3ZaeTh4ZEdZd2NqWTNhQ0ljQ2haVGFXZHVZWFIxY21VZ1JHVnVkR0ZzSUVkeWIzVndFQUlZQXcSdQoDbHFpEm5DaFpUYVdkdVlYUjFjbVVnUkdWdWRHRnNJRWR5YjNWd1NPLXhydERsZ0lDQUNGb2tFQUFRQVJBQ0dBQVlBUmdDSWhaemFXZHVZWFIxY21VZ1pHVnVkR0ZzSUdkeWIzVndrZ0VIWkdWdWRHbHpkQRISCgN0YnMSC2xyZjohM3NJQUU9EhsKAXESFlNpZ25hdHVyZSBEZW50YWwgR3JvdXAaEmxvY2FsLXBsYWNlLXZpZXdlchgKIImW74wO'
		resp= get_business_page(url, page)

		result= []
		result.append(asdict(resp))

		if result:
			print(result)
			append_to_csv(result, 'vitsit_later_dental_leads')
		else:
			print("No businesses data was scraped.")
		input(">>>")

		context.close()
		return resp

#scarpe google map listings
# def main(search_for):
#   with sync_playwright() as p:
#     context = p.chromium.launch_persistent_context(
# 	    user_data_dir="./playwright_profile",
# 	    headless=False,
# 		)

#     page = context.new_page()
#     url = 'https://www.google.com/maps'
#     # input(">>>")
#     resp = get_response(url, page, search_for)

#     context.close()
#     return resp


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

	# main(search_for)
	main()