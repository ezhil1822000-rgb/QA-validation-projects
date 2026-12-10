import requests
def check_get_endpoint(url, params=None, headers=None, timeout=5):
    output={}
    try:
        response=requests.get(url,params=params,headers=headers, timeout=timeout)
    except requests.exceptions.Timeout:
        output={"ok":False,"status_code":None, "timed_out":True, "data":None}
        return output 
    else:    
        output={"ok":response.status_code==200,"status_code":response.status_code, "timed_out":False, "data":response.json() if response.status_code==200 else None}
        return output


def main():
    res1=check_get_endpoint(
        url="https://httpbin.org/get",
        params={"project": "phase1_qa", "dataset": "mini_northwind"},
        headers={"User-Agent": "api-validator/1.0", "Accept": "application/json", "X-Run-Id": "w7-d2"},
        timeout=5)
    res2=check_get_endpoint(url="https://httpbin.org/delay/1",params=None,headers=None,timeout=4)
    res3=check_get_endpoint(url="https://httpbin.org/delay/3",params=None,headers=None,timeout=1)

    print("[CHECK 1 - HEADERS/PARAMS] ok=",res1["ok"],
          " | status=",res1["status_code"],
          " | timed_out=",res1["timed_out"],
          " | user_agent=",res1["data"]["headers"]["User-Agent"],
           " | run_id=",res1["data"]["headers"]["X-Run-Id"],
           " | args=",res1["data"]["args"])

    print("[CHECK 2 - WITHIN TIMEOUT] ok=",res2["ok"],
          " | status=",res2["status_code"],
          " | timed_out=",res2["timed_out"])
    print("[CHECK 3 - EXCEED TIMEOUT] ok=",res3["ok"],
          " | status=",res3["status_code"],
          " | timed_out=",res3["timed_out"])
if __name__=="__main__":
    main()
