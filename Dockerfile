FROM rocker/shiny:4.6.2

WORKDIR /srv/shiny-server

RUN apt-get update && apt-get install -y \
    python3 \
    python3-venv \
    python3-dev \
    build-essential \
    libcurl4-openssl-dev \
    libssl-dev \
    libxml2-dev \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /opt/venv

ENV RETICULATE_PYTHON=/opt/venv/bin/python

COPY requirements.txt .

RUN /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

RUN R -e "options(timeout=600, repos=c(CRAN='https://cran.rstudio.com')); pkgs <- c('shiny','ggplot2','DT','dplyr','plotly','reticulate'); install.packages(pkgs); missing <- pkgs[!sapply(pkgs, requireNamespace, quietly=TRUE)]; if(length(missing)>0) stop(paste('Missing packages:', paste(missing, collapse=', ')))"
COPY . /srv/shiny-server/

EXPOSE 3838
