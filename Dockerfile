# Install Python
FROM python:3.13-slim

#Create a virtual environment
RUN python -m venv /opt/venv

# Set the virtual environment as the current location
ENV PATH=/opt/venv/bin:$PATH

# Upgrade pip
RUN pip install --upgrade pip

# Set Python-related environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install OS dependencies for our mini VM
RUN apt-get update && apt-get install -y \
    libpq-dev \
    libjpeg-dev \
    libcairo2 \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Create the code directory and set working directory
WORKDIR /code

# 1. Copy ONLY the requirements file first to leverage caching
COPY requirements.txt /tmp/requirements.txt

# 2. Install Python requirements (this layer is now cached unless requirements.txt changes)
RUN pip install -r /tmp/requirements.txt

# 3. Copy the project source code LAST (changes here won't trigger pip/apt re-installs)
COPY ./src /code

# Make the runtime script executable and copy it over
COPY ./boot/docker-run.sh /opt/run.sh
RUN chmod +x /opt/run.sh

# Clean up apt cache to reduce image size
RUN apt-get remove --purge -y \
    && apt-get autoremove -y \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Run the project via runtime script
CMD ["/opt/run.sh"]
