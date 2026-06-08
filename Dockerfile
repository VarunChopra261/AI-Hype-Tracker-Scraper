# Dockerfile for Apify Actor
FROM apify/actor-python:3.11

# Copy all source files
COPY . ./

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Run the actor
CMD ["python", "apify_actor.py"]
