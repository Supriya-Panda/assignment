# Adding an Item to Inventory through the API

To add an item to the inventory through the API, you need to use the appropriate endpoint and include the required metadata fields in your API request. Here’s a detailed step-by-step guide to help you understand the process:

## Step 1: Understand the API Endpoint

The endpoint for adding an inventory item typically looks like this:
```
POST /api/inventory
```

## Step 2: Prepare the Request

You will need to send a POST request to this endpoint with the following fields included in the body of your request:

### Required Metadata Fields:
- **year**: The release year of the item (e.g., 2023).
- **actors**: A list of key actors in the film (e.g., ["Actor One", "Actor Two"]).
- **imdb_rating**: The IMDb rating of the film (e.g., 8.7).
- **rotten_tomatoes_rating**: The Rotten Tomatoes rating (e.g., 96).
- **film_locations**: A list of primary locations where the film was shot (e.g., ["Location One", "Location Two"]).

### Example Request Body:
```json
{
    "year": 2023,
    "actors": ["Actor One", "Actor Two"],
    "imdb_rating": 8.7,
    "rotten_tomatoes_rating": 96,
    "film_locations": ["Location One", "Location Two"]
}
```

## Step 3: Set Up Authentication

Make sure to include any necessary authentication tokens in your request headers. This might look something like:
```plaintext
Authorization: Bearer YOUR_ACCESS_TOKEN
```

## Step 4: Send the Request

Using a tool like Postman, Curl, or your preferred HTTP client in code:
```plaintext
curl -X POST https://api.example.com/api/inventory \
     -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"year": 2023, "actors": ["Actor One", "Actor Two"], "imdb_rating": 8.7, "rotten_tomatoes_rating": 96, "film_locations": ["Location One", "Location Two"]}'
```

## Step 5: Handle the Response

After sending the request, you will receive a response from the server indicating whether the addition was successful or if there were any errors. Be sure to check for any error messages and handle them accordingly. 

## Conclusion

This is a basic overview of how to add an item to the inventory through the API with the specified fields. Adjust the request details as necessary based on the specific API you are working with, and always refer to the official API documentation for the most accurate and detailed instructions.