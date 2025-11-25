#Scrape Master Page and Save to CSV
import requests
import json
import csv
import os
import re

def read_from_json_file(json_file):
    status = False
    data_token = json.load(open(json_file, 'r'))
    access_token = data_token.get("gtp.accessToken", None)
    user_info = data_token.get("gtp.userInfo", None)
    secure_ss = data_token.get("__Secure.ss-tkn-internal", None)
    if access_token and user_info and secure_ss:
        status = True
        print("read from json file success")
        return status, access_token, user_info, secure_ss
    return status, access_token, user_info, secure_ss

def get_current_cookies(set_cookie_header_string):
    status = True
    dict = {}
    cookie_names = [
        "gtp.accessToken",
        "gtp.userInfo",
        "__Secure.ss-tkn-internal"
    ]
    for name in cookie_names:
        pattern = re.compile(rf'{re.escape(name)}=([^;,]+)')
        match = pattern.search(set_cookie_header_string)
        value = "Not Found"
        if match:
            value = match.group(1).strip()
        
        if value == "Not Found":
            status = False
            break
        dict[name] = value
    print("get current cookies success")
    return status, dict

def get_access_token():
    url = "https://kendali.inaproc.id/api/auth/session"
    status_get_cookies, cookies_dict, output_data = False, {}, {}
    updated_token_json_file = "/Users/tombin/code/lkppEmail/updatedtoken.json"
    if os.path.exists(updated_token_json_file):
        status, access_token, user_info, secure_ss = read_from_json_file(updated_token_json_file)
        if status:
            print("set-up cookies")
            cookies = {
                "gtp.accessToken": access_token,
                "gtp.userInfo" : user_info,
                " __Secure.ss-tkn-internal" : secure_ss
            }

            headers = {
                "User-Agent": "Mozilla/5.0",
                "Accept": "application/json"
            }

            resp = requests.get(url, headers=headers, cookies=cookies)
            status_get_cookies, cookies_dict = get_current_cookies(resp.headers.get("Set-Cookie"))
            try:
                print("get access token success")
                output_data = resp.json()
            except:
                output_data = {}
            
    return status_get_cookies, cookies_dict, output_data

#setup csv
csv_file = "data_master_test.csv"
fieldnames = ["id","sellerId", "brandOwner", "brandName", "applicationNumber"]

#csv function
def append_to_csv(filename, data, fieldnames):
    """Appends a list of dictionaries to an existing CSV file."""
    
    # Check if the file already exists (to decide if we need to write the header)
    file_exists = os.path.exists(filename)
    
    try:
        # Open the file in append mode ('a'). 
        # newline='' prevents extra blank rows on Windows.
        with open(filename, 'a', newline='', encoding='utf-8') as csvfile:
            
            # Create a DictWriter object
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            # Write the header ONLY if the file is new (i.e., didn't exist before)
            if not file_exists:
                writer.writeheader()
                print(f"Created new file and wrote header to {filename}.")

            # Write the new data rows
            writer.writerows(data)
            
        print(f"✅ Successfully appended {len(data)} records to {filename}.")

    except Exception as e:
        print(f"❌ An error occurred while writing the CSV file: {e}")


#setup headers parameter
url = "https://kendali.inaproc.id/graphql"
cookie = "_ga=GA1.1.204856545.1762964287; _ga_BQJ5K71QF6=GS2.1.s1763001742$o2$g0$t1763001770$j32$l0$h0; _ga_H0DYFJVWX9=GS2.1.s1763001770$o1$g1$t1763001778$j52$l0$h0; __Host.csrf-tkn-internal=e8c14723f925d1fcb7f39f7b51323ea776c49ec4117a3d445db489c239825b1c%7Ced5d1a0493ecebf047d845a5b30694351e7364bb29d5bec6efcdc151b3bb33a4; __Secure.clbk-url-internal=https%3A%2F%2Fkendali.inaproc.id%2F; gtp.latestLogin=userId=01JKCNVRPDY7S0DETKT63QZM46&iat=1763001779; _cfuvid=9HeSE4Ntb_O1bqCYeP2svkh2QBoruYZmRCMJbxOP4Pg-1763129781915-0.0.1.1-604800000; gtp.accessToken=eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6IkVIc0s0SkZzSUtjNzVvMWRyUGxCSCJ9.eyJndHBfdXNlcl9pZCI6IjAxSktDTlZSUERZN1MwREVUS1Q2M1FaTTQ2IiwiZ3RwX3BlcnNvbmEiOnsiaW5zdGl0dXRpb25JZCI6IjAxSkJKV0ozS1YwN0I2VEFDRFdWQkc2UE1SIiwiaW5zdGl0dXRpb25UeXBlIjoiS0VNRU5URVJJQU4iLCJpc1Rlc3QiOmZhbHNlLCJsZWdhY3lBcHBzVXNlcklkIjowLCJsZWdhY3lBcHBzVXNlcklkX3N0ciI6IjAiLCJsZWdhY3lBcHBzVXNlcm5hbWUiOiIiLCJwZXJzb25hSWQiOiIwMUpLQ1BOMEsxV1ZRRDIzWFA5VkZCUkVWOCIsInBlcnNvbmFPd25lciI6IjAxSktDTlZSUERZN1MwREVUS1Q2M1FaTTQ2Iiwicm9sZSI6IkFETUlOX1BFTkdFTE9MQSIsInVzZXJJZCI6IjAxSktDTlZSUERZN1MwREVUS1Q2M1FaTTQ2In0sImlzcyI6Imh0dHBzOi8vbG9naW4tYWt1bi5pbmFwcm9jLmlkLyIsInN1YiI6ImF1dGgwfDY3YTQzMDlkOWNjM2JjMDExZTdhNTk3NiIsImF1ZCI6WyJodHRwczovL2Fndy1hZG1pbi5pbmFwcm9jLmlkLyIsImh0dHBzOi8vcHJvZC5ndHAtcHJvZC5hdXRoMGFwcC5jb20vdXNlcmluZm8iXSwiaWF0IjoxNzYzMjc2NDIwLCJleHAiOjE3NjMyNzczMjAsInNjb3BlIjoib3BlbmlkIHByb2ZpbGUgZW1haWwgb2ZmbGluZV9hY2Nlc3MiLCJhenAiOiJIcVdJQWwwbFdCazJrRjBhemVVUGNKSzh6aXVkUWZJZyIsInBlcm1pc3Npb25zIjpbXX0.YxnJtRBLz0RVr4yaFu-Ikqzigpvv7uY4G3Wfi4VqQlsDh4DoVjhwY_QyQQO7KKVklMW9HQxDZotZ_l39Pit4oTStAk_QHr1s4-IHEODKh0TE4Mpzhn-V6UWXBq2FoA3hNLnQrQaj2Ty6-UyblzOyIDKdN7VNCvhL8-6y2PcwXDdHiII0TBdqkpWAPRaOFSRmqScrI7YJ7URsLhCRHtmIxGaMNE_Gtt4UaEhEftDAbLcbmUOJobg9oyEeg8JtBo-jTu-80DatZnV5cFPewbXnfuNzejLlxVQWxuMezgOGWFD2tlLK3GlzGwxKDixhZ7iwwCx0GGv5InGTl4c1giEbXw; gtp.expiredToken=1763277320; gtp.userInfo=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.IntcInVzZXJcIjp7XCJpZFwiOlwiMDFKS0NOVlJQRFk3UzBERVRLVDYzUVpNNDZcIixcIm5hbWVcIjpcIkhhbm5pZiBJenphdHVsIElzbGFtXCIsXCJ1c2VybmFtZVwiOlwiaGFubmlmaXp6YXR1bFwiLFwiZnVsbE5hbWVcIjpcIkhhbm5pZiBJenphdHVsIElzbGFtXCIsXCJwaG9uZVwiOlwiKzYyODU3OTk0MTA1MDJcIixcImlzU2VsbGVyXCI6ZmFsc2UsXCJyb2xlXCI6XCJBRE1JTl9QRU5HRUxPTEFcIixcImluc3RpdHV0aW9uSWRcIjpcIjAxSkJKV0ozS1YwN0I2VEFDRFdWQkc2UE1SXCIsXCJsZWdhY3lBcHBzVXNlcklkXCI6XCJcIixcImxlZ2FjeUFwcHNVc2VybmFtZVwiOlwiXCIsXCJwZXJzb25hSWRcIjpcIjAxSktDUE4wSzFXVlFEMjNYUDlWRkJSRVY4XCIsXCJwZXJzb25hT3duZXJcIjpcIjAxSktDTlZSUERZN1MwREVUS1Q2M1FaTTQ2XCIsXCJwZXJtaXNzaW9uc1wiOltcIm1hc3RlclByb2R1Y3Q6dmlld1wiLFwibWFzdGVyUHJvZHVjdDphY3Rpb25cIixcInByb2R1Y3Q6dmlld1wiLFwicHJvZHVjdDphY3Rpb25cIixcIm9yZGVyOnZpZXdcIixcIm1vbmV2OnZpZXdcIixcIm1vbmV2OmFjdGlvblwiLFwiY206dmlld1wiXX0sXCJpYXRcIjoxNzYzMjYzMjgyLFwiZXhwXCI6MTc2MzM0OTY4MixcImp0aVwiOlwiNWZiNzI2MGMtNDliOS00Zjk0LWEwMzMtZjgzOTU3OTk1ODA5XCJ9Ig.VlzE20Fckf7m9plmm8DOM9xcbFPmVhXJ5HCihSo1IqE; __Secure.ss-tkn-internal=eyJhbGciOiJkaXIiLCJlbmMiOiJBMjU2R0NNIn0..rVg18lMTtuL38lpk.ILiPhAZRoArR_ch_orkOUfd3Z5vCIFxlm9pRJZfDDIlweXL6gJ49vGFKwxqHn66OQLTY0bPQ-gQ20fH0YKT43LF9EJbzDN-pEtna1qRcu5yv0hTEEDymdtT0i18HBc0UF9HwnCMp9lFJpFoNOwTiqzbT6h44DY1OETCi-99W3UbKsc0ZjjBKNHDLg01eNBM6m4duDzf2omvpQnOhXvgwMGA8Rw3LSp3m4e1W3F3p-_DYz2VSvGHJ7CsQ1VUzbaKp9yKZem1zrgXEtXprg1KUM40mW-PrwFcVmbmBGLZaeI6j1gSVuoxJAFAx_b-Fq7gwx84JEdM_6Y7ZwDbU1u90AJZQVC03KzO4YRU0aPGtIad0mANo58kh2mpsqx_34plgiaBPPhnTmVT1dczUeSgHeKqAu3b4DMHrxH5Qqx9Drf03RsSWcjxwIKXo1T_2REwwWcVV7hG7JbwpOTA2C6v9B8mIqYbASwt18gLT1stfXkS_HgdWQ4OkYXOnshPHZs0A4puI0fSp-rwCDu2EwYpegCHiSVylnxihGKSWRKHlK6OMivMxb0AZOsq0K1hbnXn4MYDAq7bdC998XJMz4SvowS-Grw5x7Zk-2W1Pdcm5LNRk22VvSxp7IzNIwAlehcdL9a0wXC8XdEcm07rgAxARoDGzmm20UvLWQRT6yQgK-6DRZR5N9S-kTl-5H146ZEZo23iRKKoZUV7IAWYi6CwuIorjXsj-rDhHg8EzzSiKvHmd9f8fqwkNLy_oM7xnTNVVmEFFKS5iD1TTRyqRQ3Q07iDsJZDNxKAxHuDXew0I1AYcJwAm0O7hnnsBALyDAbioviSDLzqD_PmfJ5F4zNBzayIojCyiG2miiUvlkbHRK53GPUy-habvax7bts2QXmVNQMe4SdM2jCWqdLbfFes1vx_6_Wi3J6vGLT_k3rM6Y-kTys8CeJibVUPWjUWDAtuwGH1FpK_ry_ORgxYilTCw7aUIWUlYffHyaNZ2_RMMV5AZcQ1OY01iWvwFSg9M8Hxil5eBbkL4Mu5Weodq5aTlAdeCpgnAjKsebrnjHzp3dVTs3QFbbIdFQf1p1lasxj3I1PFOLFowRk2clmwEKsI5bi47hR-XeKunbwj45zuzn6pVuAZ2xfGka-TN9A-z-z1E5ESFJ2iNNChoM4Tv_LFB29aNharkZVGJ0Vni990xOu5ykTPGETFwM1HzTBdHPVB53tRwLEzPgNM17Mqhr4mugOAqeU3Oo4znmQFreffdDZMAWmRj5wDwADkYSn0h2Md56r_WnMYpGyknOIexxX60KLJqYKFSVTLXHsy1KCFkhdrIb79bL7FFesDz07cUYKEO8RJa13bn5tl2FllgybgcxUC6aS5goTO9dRqqTC-DpvZCGr-TeHVJMnUy0pPFNLmNQfvl6NzlZebw2lid06tlxvlEaLBDaQoPNsWYac1r2d41GsuAORemKHHv4nQq8I1Yp_tw3P_JMpmvOJJRQXW8dsat4eKBu3f44Cd9XP9gsPM7vR16wx-sj25mU9L9S1HCQ8iaTjxAjKZ4q5jXFAIqxUrBZ4eovY9tX9xEdrzKqMpTxgVtAajhQ1opswh2wK5bJTIeS6w8qbq3NoSRkUZ3gWbiiezL5UKSUX4YV2eDzr50aSbG4MhIibe6RW3HXewyGJJZrkmG1vSTRRkq8Zj8FL92HIUd4IFstH-cZa_Od_kFh5JFgEcmiS97iNkmJvD-GVr-vl0V0CQFRZWdMzMoNF4zgUGYjW1ASofrXMQNTLPytraiY3L0M9l9uSLW6I2jim_4G5TLdWDUOn7lqoN3E-aF0UderhRXbLW5tEZvNcciRiDkaY-OMAodJE5PTM70kFQ7aadmlsXzsDLwdHcV4CQUzzAy4guP6Ys0z73zW34tSUIpAS0TB_gg1d9HS_9NW3IU-Ibg24SvDwXcnvmZITIcxcEjzA7znhMrvOgEF_SWgYQzAe30wR9gsU7T_OrCc-0-aatV8kP2tjOpLmsrS7mjHlPMPj9vZuyD9lJRtKfmSjOYN2HSfe-AHyGzUTMTJTifP8pa1EzrvggGWr3iWRS6NQk81VPBGrWORQnQmyPTMIBhnU3WUCR-i3X3wgRcpwjn5yh9dEPMGgX3H9zNTSOMGEmcX6ZbKovAqXREMmf7ZCW9LnYyRQnSoGL4FQF71PlrveaeyLnpcQ41D3yzJ_Oo38d3yYKl68u0Pa0ZnBhoeyaWVf36Y2gKpBlB9QMGRaHBbfzTD51boDWlHGLOyBAhd0Sf1yAT-c9szdhjfuuB_oVhttulC6H6-Jme9lXZVgTQtvnYJ5--W3ouqKgy1-VTQj__ZQyxEH6lN2KwfYe5VcWy8cyrElZ4rdybuqN8qY6eFiypUmgwcUQuOfpxTe_bxyTgFuVyTvo5Zd8msXh_IqLUtb8U0KdjC0oDt0sfKNJ3Cp1KrZlHJmRTslWlxNRERIe7diO-1QZVv8zP2Rqnb_oDOzkDWFUjOadRJioHqN_kx7cSj58FwpYUBE2FXxY4iABgeSA-uDlKYJzCjc_vs9ssLetTriu2BLhgnVT6z8i7We43stVI4ven4ySxIMveVR4B7PjJbp0YoYiVoTu_xVkUgud8K10ShST1na5rtUMbyyeodniFVMZ_VbXvktlS8ahlKm1mmatuKs2D-82rw-8XDYA1BpGujMMp_as97Bgw1TI0uIx5lZbTrT-HrVNHDUsWH8W5tUsSVyoDX4c.LahbXe-YTsuDljPknPYegg; _ga_68L8K23E8Q=GS2.1.s1763276423$o15$g1$t1763276432$j51$l0$h0"

#setup headers
headers = {
    "Cookie" : cookie,
    "User-Agent": "Mozilla/5.0 (compatible; MyApp/1.0)",
    "Content-Type": "application/json",
}


#setup payload to get lastPage index
payload = {
            "query": "query ($_v0_id: String!, $_v1_input: ListProductPrincipalInput!) {\n  _v0_getInstitutionByID: getInstitutionByID(id: $_v0_id) {\n    ... on Institution {\n      __typename\n      company {\n        bentukUsaha\n        bidangIndustri\n        id\n        name\n        status\n      }\n      institution {\n        institutionType\n      }\n      klpd {\n        jenisKlpd\n        kodeKlpd\n        namaKlpd\n        namaKlpdEcatalog\n        namaKlpdPadi\n        namaKlpdSakti\n        namaKlpdSipd\n        namaKlpdSirup\n      }\n      satker {\n        kodeKlpd\n        namaKlpd\n        institutionId\n        jenisSatker\n        kodeSatker\n        namaSatker\n        namaSatkerEcatalog\n        namaSatkerPadi\n        namaSatkerSakti\n        namaSatkerSipd\n        namaSatkerSirup\n        namaSatkerTrx\n      }\n    }\n    ... on GenericError {\n      __typename\n      code\n      message\n      reqId\n    }\n  }\n  _v1_productPrincipalList: productPrincipalList(input: $_v1_input) {\n    ... on ListProductPrincipalResponse {\n      total\n      perPage\n      currentPage\n      lastPage\n      items {\n        updatedAt\n        type\n        status\n        sellerId\n        reason\n        id\n        createdAt\n        brandStatus\n        brandOwner\n        brandName\n        approvalByUserID\n        approvalByPersonaID\n        approvalAt\n        applicationNumber\n        documents {\n          id\n          createdAt\n          principalId\n          token\n          updatedAt\n        }\n      }\n    }\n    ... on GenericError {\n      __typename\n      code\n      message\n      reqId\n    }\n  }\n}",
            "variables": {
                "_v0_id": "01JBJWJ3KV07B6TACDWVBG6PMR",
                "_v1_input": {
                    "filter": {
                        "sources": [
                            "ISBN",
                            "KFA_ALKES",
                            "KFA_FARMASI",
                            "SIPASTI"
                        ]
                    },
                    "pagination": {
                        "page": 1,
                        "perPage": 100
                    }
                }
            }
}

try:
    print(f"Request URL: {url}")
    print(f"Request Headers: {headers}")
    print(f"Request Payload: {payload}")
    print("-" * 60)
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        try:
            data = response.json()
            lastPage = 100
            print("lastPage : ", lastPage)
        except requests.exceptions.JSONDecodeError:
            print("\nResponse Content (not JSON):")
            print(response.text)

    else:
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {response.headers}")
        print(f"Response Body: {response.text}")
except requests.exceptions.RequestException as e:
        # Handle network or request-related errors
        print(f"An error occurred: {e}")

startPage = 1
for currentPage in range(100,startPage-1,-1):
    status_token, data, output_data = get_access_token()
        
    if status_token:
        print("getting new_token, new_user_info, new_secure_ss success")
        new_token, new_user_info, new_secure_ss = data["gtp.accessToken"], data["gtp.userInfo"], data["__Secure.ss-tkn-internal"]

    if status_token:
        print("status token is true")
        cookies = {
            "gtp.accessToken": new_token,
            "gtp.userInfo" : new_user_info,
            " __Secure.ss-tkn-internal" : new_secure_ss
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; MyApp/1.0)",
            "Content-Type": "application/json",
        }
        print("Working on currentPage ",currentPage)
        payload = {
                "query": "query ($_v0_id: String!, $_v1_input: ListProductPrincipalInput!) {\n  _v0_getInstitutionByID: getInstitutionByID(id: $_v0_id) {\n    ... on Institution {\n      __typename\n      company {\n        bentukUsaha\n        bidangIndustri\n        id\n        name\n        status\n      }\n      institution {\n        institutionType\n      }\n      klpd {\n        jenisKlpd\n        kodeKlpd\n        namaKlpd\n        namaKlpdEcatalog\n        namaKlpdPadi\n        namaKlpdSakti\n        namaKlpdSipd\n        namaKlpdSirup\n      }\n      satker {\n        kodeKlpd\n        namaKlpd\n        institutionId\n        jenisSatker\n        kodeSatker\n        namaSatker\n        namaSatkerEcatalog\n        namaSatkerPadi\n        namaSatkerSakti\n        namaSatkerSipd\n        namaSatkerSirup\n        namaSatkerTrx\n      }\n    }\n    ... on GenericError {\n      __typename\n      code\n      message\n      reqId\n    }\n  }\n  _v1_productPrincipalList: productPrincipalList(input: $_v1_input) {\n    ... on ListProductPrincipalResponse {\n      total\n      perPage\n      currentPage\n      lastPage\n      items {\n        updatedAt\n        type\n        status\n        sellerId\n        reason\n        id\n        createdAt\n        brandStatus\n        brandOwner\n        brandName\n        approvalByUserID\n        approvalByPersonaID\n        approvalAt\n        applicationNumber\n        documents {\n          id\n          createdAt\n          principalId\n          token\n          updatedAt\n        }\n      }\n    }\n    ... on GenericError {\n      __typename\n      code\n      message\n      reqId\n    }\n  }\n}",
                "variables": {
                    "_v0_id": "01JKCPN0K1WVQD23XP9VFBREV8",
                    "_v1_input": {
                        "filter": {
                            "sources": [
                                "ISBN",
                                "KFA_ALKES",
                                "KFA_FARMASI",
                                "SIPASTI"
                            ]
                        },
                        "pagination": {
                            "page": currentPage,
                            "perPage": 100
                        }
                    }
                }
       }
        try:
            # Send the POST request
            response = requests.post(url, headers=headers, json=payload, cookies=cookies)

            # Check for a successful response (status code 200)
            if response.status_code == 200:
                print("✅ Request Successful!")
                print(f"Status Code: {response.status_code}")

                # Try to print the JSON response content if applicable
                try:
                    data = response.json()
                    itemPages = data.get("data",{}).get("_v1_productPrincipalList",{}).get("items",[])
                    data_per_pages = []
                    for item in itemPages:
                        product_data = {
                            "id" : item.get("id",None),
                            "sellerId" : item.get("sellerId",None),
                            "brandOwner" : item.get("brandOwner",None),
                            "brandName" : item.get("brandName",None),
                            "applicationNumber" : item.get("applicationNumber",None)
                        }
                        data_per_pages.append(product_data)
                    append_to_csv(csv_file, data_per_pages, fieldnames)
    #                 pretty_data = json.dumps(data_per_pages, indent=4)
    #                 print(pretty_data)

                except requests.exceptions.JSONDecodeError:
                    print("\nResponse Content (not JSON):")
                    print(response.text)

            else:
                print(f"❌ Request Failed with Status Code: {response.status_code}")
                print(f"Response Content: {response.text}")

        except requests.exceptions.RequestException as e:
            # Handle network or request-related errors
            print(f"An error occurred: {e}")