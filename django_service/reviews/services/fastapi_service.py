import httpx
from django.conf import settings

def check_fastapi_connection():
    url=f"{settings.FASTAPI_BASE_URL}/" #get FastAPI address 

    try:
        response=httpx.get(url,timeout=5) # send get request (timeout-5 wait for 5 sec)
        response.raise_for_status() # raise http status if error
        return response.json() #json response into python data
    except httpx.RequestError as error:
        return {
            "error": f"Unable to connect to Fastapi:{error}"
        }
    except httpx.HTTPStatusError as error:
        return {
            "error":f"fastAPI returned an error:{error}"
        }

# Create a function to fetch all reviews
# Django calls get_all_reviews().
# HTTPX sends a GET request to FastAPI.
# FastAPI fetches review records from MySQL.
# FastAPI returns JSON data.
# Django receives that data. 
def get_all_reviews():
    url=f"{settings.FASTAPI_BASE_URL}/reviews"
    try:
        response=httpx.get(url,timeout=10)
        response.raise_for_status()
        return response.json()
    except httpx.RequestError as error:
        return{
            "error": str(error)
        }

    except httpx.HTTPStatusError as error:
        return {
            "error": str(error)
        }

# Create the POST API function in the service layer
# Now we'll send the form data from Django to FastAPI.

def create_review_api(data):
    url = f"{settings.FASTAPI_BASE_URL}/"

    try:
        response = httpx.post(url, json=data, timeout=10)
        response.raise_for_status()
        return response.json()

    except httpx.RequestError as error:
        return {"error": str(error)}

    except httpx.HTTPStatusError as error:
        return {
            "error": error.response.text,
            "status_code": error.response.status_code
        }



# When you click a review ID in the history table, it will display the complete details of that review.
"""
Receives a review ID.
Sends a GET request to FastAPI.
FastAPI fetches that review from MySQL.
Django receives the review details as JSON.
"""
def get_review_by_id_api(review_id):
    url = f"{settings.FASTAPI_BASE_URL}/reviews/{review_id}"

    try:
        response = httpx.get(url, timeout=10)
        response.raise_for_status()
        return response.json()

    except httpx.RequestError as error:
        return {"error": str(error)}

    except httpx.HTTPStatusError as error:
        return {
            "error": error.response.text,
            "status_code": error.response.status_code
        }

# Django service for updating a review

"""
Receives the review ID and updated data.
Sends a PUT request to FastAPI.
FastAPI calls your existing update_review_by_id() CRUD function.
Your CRUD function generates a fresh prediction and updates the existing database record."""
def update_review_api(review_id, data):
    url = f"{settings.FASTAPI_BASE_URL}/reviews/{review_id}"

    try:
        response = httpx.put(url, json=data, timeout=10)
        response.raise_for_status()
        return response.json()

    except httpx.RequestError as error:
        return {"error": str(error)}

    except httpx.HTTPStatusError as error:
        return {
            "error": error.response.text,
            "status_code": error.response.status_code
        }


#Djnago service for partial update

def patch_review_api(review_id,data):
    url=f"{settings.FASTAPI_BASE_URL}/reviews/{review_id}" 
    try:
        response=httpx.patch(url,json=data,timeout=10)
        response.raise_for_status()
        return response.json()
    except httpx.RequestError as error:
        return{
            "error":str(error)
        }
    except httpx.HTTPStatusError as error:
        return{
            "error":error.response.text,
            "status code": error.response.text

        }

# Django service for delete a review
def delete_review_api(review_id):
    url=f"{settings.FASTAPI_BASE_URL}/reviews/{review_id}" 

    try:
        response=httpx.delete(url,timeout=10)
        response.raise_for_status()
        return response.json()

    except httpx.RequestError as error:
        return{
            "error":str(error)
        }

    except httpx.HTTPStatusError as error:
        return{
            "error":error.response.text,
            "status code": error.response.status_code
        }