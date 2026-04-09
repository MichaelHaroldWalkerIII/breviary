import datetime
import requests
from bs4 import BeautifulSoup
from dateutil.parser import parse as date_parse

# Required libraries: requests, beautifulsoup4, python-dateutil
# Install once with: pip install requests beautifulsoup4 python-dateutil

def get_saint_of_the_day(date):
    """Fetch saint/feast using the Inadiutorium liturgical calendar API"""
    year, month, day = date.year, date.month, date.day
    url = f"http://calapi.inadiutorium.cz/api/v0/en/calendars/default/{year}/{month}/{day}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        celebrations = data.get('celebrations', [])
        if celebrations:
            # Most important celebration usually comes first
            return celebrations[0].get('title', "Unknown feast")
        return "No particular feast or saint listed for this day."
    except Exception as e:
        return f"Could not fetch saint/feast: {str(e)}"


def get_divine_office(hour, date, language='English', version='Rubrics 1960'):
    """Fetch the Divine Office hour from divinumofficium.com"""
    month, day, year = date.month, date.day, date.year
    date_str = f"{month}-{day}-{year}"
    command = f"pray{hour.capitalize()}"
    url = f"http://www.divinumofficium.com/cgi-bin/horas/officium.pl?date={date_str}&command={command}&version={version.replace(' ', '%20')}&lang2={language}"
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        table = soup.find('table', summary='Latin-English parallel')
        if not table:
            return "Could not locate the office content on the page."
        
        office_text = []
        for tr in table.find_all('tr'):
            tds = tr.find_all('td')
            if len(tds) >= 2:
                # English is usually in the second column
                english = tds[1].get_text(separator='\n', strip=True)
                if english.strip():
                    office_text.append(english)
            elif len(tds) == 1:
                text = tds[0].get_text(separator='\n', strip=True)
                if text.strip():
                    office_text.append(text)
        return '\n\n'.join(office_text) if office_text else "No content extracted."
    except Exception as e:
        return f"Error loading {hour}: {str(e)}"


def main():
    print("══════════════════════════════════════════════════════════════")
    print("   Electronic Interactive Breviary  (1960 rubrics, English)   ")
    print("══════════════════════════════════════════════════════════════")
    
    today = datetime.date.today()
    print(f"Today is: {today.strftime('%A, %B %d, %Y')}")
    
    # Let user choose date or use today
    date_input = input("\nEnter date (YYYY-MM-DD) or press Enter to use today: ").strip()
    
    if date_input:
        try:
            selected_date = date_parse(date_input).date()
        except ValueError:
            print("Invalid date format → falling back to today.")
            selected_date = today
    else:
        selected_date = today
    
    print(f"\nUsing date: {selected_date.strftime('%A, %B %d, %Y')}")
    
    # Show saint/feast
    saint = get_saint_of_the_day(selected_date)
    print(f"\nSaint / Feast of the Day:  {saint}")
    print("══════════════════════════════════════════════════════════════")
    
    # Available hours
    hours = ['Matins', 'Lauds', 'Prime', 'Terce', 'Sext', 'None', 'Vespers', 'Compline']
    print("Available hours of the Divine Office:")
    print(", ".join(hours))
    print("(Tip: Matins = Office of Readings with proper lessons)")
    print("══════════════════════════════════════════════════════════════")
    
    while True:
        hour_input = input("\nWhich hour would you like to pray? (or 'q' to quit): ").strip().title()
        
        if hour_input.lower() == 'q':
            print("\nLaudate Dominum omnes gentes! Until next time. ✝\n")
            break
            
        if hour_input in [h.title() for h in hours]:
            print(f"\n────────── {hour_input.upper()} ──────────")
            print(f"     {selected_date.strftime('%b %d, %Y')}     ")
            print("───────────────────────────────\n")
            
            office = get_divine_office(hour_input, selected_date)
            print(office)
            print("\n───────────────────────────────")
        else:
            print("Sorry, that's not a valid hour. Try again (e.g. Lauds, Vespers, etc.)")


if __name__ == "__main__":
    main()