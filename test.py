import requests
print('Testing with your Excel file...')
with open('/Users/runchuanfeng/Documents/work_folder/Socratics_ai/Libre/export-test11-2025-09-04.socraticsai.xlsx', 'rb') as f:
    files = {'file': ('toms_model.xlsx', f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
    response = requests.post('http://localhost:8085/convert/excel-to-pdf', files=files, timeout=60)
    print(f'Status: {response.status_code}')
    if response.status_code == 200:
        with open('test.pdf', 'wb') as pdf_file:
            pdf_file.write(response.content)
        print(f'Success! PDF saved: {len(response.content)} bytes')
    else:
        print(f'Error: {response.text}')