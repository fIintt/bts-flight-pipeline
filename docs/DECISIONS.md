# Supersede files

- Derive the month from the data, not from the file name. Take it from the file's flight dates, and reject the file at the gate if it spans more than one month. This also catches a mislabelled download.
- Cost: If a newer file is loaded, followed by an older one, the older one wins.