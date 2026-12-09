import httpx


class OpenFDAService:

    BASE_URL = "https://api.fda.gov/drug/ndc.json"

    def __init__(self):
        self.timeout = 20

    async def search_medicines(self, medicine_name: str):

        params = {
            "search": (
                f'generic_name:"{medicine_name}" '
                f'OR brand_name:"{medicine_name}"'
            ),
            "limit": 10
        }

        async with httpx.AsyncClient(
            timeout=self.timeout
        ) as client:

            response = await client.get(
                self.BASE_URL,
                params=params
            )

            response.raise_for_status()

            data = response.json()

        return self._extract_medicines(data)

    def _extract_medicines(self, data):

        medicines = []

        for item in data.get("results", []):

            medicine = {
                "medicine_name": item.get("brand_name"),
                "generic_name": item.get("generic_name"),
                "manufacturer": item.get("labeler_name"),
                "dosage_form": item.get("dosage_form"),
                "product_ndc": item.get("product_ndc"),
                "source": "openFDA"
            }

            medicines.append(medicine)

        return medicines


