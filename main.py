from pprint import pprint
import re
from collections import defaultdict

import csv

with open("phonebook_raw.csv", encoding="utf-8") as f:
  rows = csv.reader(f, delimiter=",")
  contacts_list = list(rows)
pprint(contacts_list)

headers = contacts_list[0] if contacts_list else []
data = contacts_list[1:] if contacts_list else []


def normalize_name(parts):
    """Приводит ФИО к формату [surname, name, patronymic]"""
    full_name = ' '.join(parts).strip()
    name_parts = full_name.split()

    if len(name_parts) == 1:
        return [name_parts[0], '', '']
    elif len(name_parts) == 2:
        return [name_parts[0], name_parts[1], '']
    elif len(name_parts) >= 3:
        return [name_parts[0], name_parts[1], ' '.join(name_parts[2:])]
    else:
        return ['', '', '']


def normalize_phone(phone):
    """Приводит телефон к формату +7(999)999-99-99 или +7(999)999-99-99 доб.9999"""
    if not phone:
        return ''

    cleaned = re.sub(r'\D', '', phone)
    extension = cleaned[11:] if len(cleaned) > 11 else None
    digits = cleaned[:11]

    formatted = f"+7({digits[1:4]}){digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
    if extension:
        formatted += f" доб.{extension}"
    return formatted

processed_contacts = []
for row in data:
    if len(row) < 7:
        continue

    name_fields = row[:3]
    surname, name, patronymic = normalize_name(name_fields)

    organization = row[3]
    position = row[4]
    phone = row[5]
    email = row[6]

    normalized_phone = normalize_phone(phone)

    processed_contacts.append([
        surname,
        name,
        patronymic,
        organization,
        position,
        normalized_phone,
        email
    ])

grouped = defaultdict(lambda: {'patronymic': None, 'organization': '', 'position': '', 'phone': '', 'email': ''})

for contact in processed_contacts:
    surname, name, patronymic, organization, position, phone, email = contact
    key = (surname, name)

    if patronymic:
        grouped[key]['patronymic'] = patronymic
    if organization:
        grouped[key]['organization'] = organization
    if position:
        grouped[key]['position'] = position
    if phone:
        grouped[key]['phone'] = phone
    if email:
        grouped[key]['email'] = email

final_contacts = []
for (surname, name), info in grouped.items():
    final_contacts.append([
        surname,
        name,
        info['patronymic'],
        info['organization'],
        info['position'],
        info['phone'],
        info['email']
    ])

if headers:
    final_contacts.insert(0, headers)

with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(final_contacts)