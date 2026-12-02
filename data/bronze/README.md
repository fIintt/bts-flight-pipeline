# BTS Reporting Carrier On-Time Performance

The data was extracted from the **Reporting Carrier On-Time Performance (1987-present)** data table of the "On-Time" database from the TranStats data library.

Each file covers one month. Files downloaded from TranStats end in `_YYYY_M` (for example `..._2001_1.zip` is January 2001). The pipeline renames them to `ontime_YYYY_MM` (for example `ontime_2001_01.csv`), so names sort chronologically. The month in the file is always verified against `FlightDate` inside the data.

## Record Layout

Fields are listed in the order they appear in each record.

### Date

| Field | Description |
|---|---|
| Year | Year |
| Quarter | Quarter (1-4) |
| Month | Month |
| DayofMonth | Day of month |
| DayOfWeek | Day of week |
| FlightDate | Flight date (yyyymmdd) |

### Airline and aircraft

| Field | Description |
|---|---|
| Reporting_Airline | Unique carrier code. When the same code has been used by multiple carriers, a numeric suffix is used for earlier users, for example PA, PA(1), PA(2). Use this field for analysis across a range of years. |
| DOT_ID_Reporting_Airline | An identification number assigned by US DOT to identify a unique airline (carrier). A unique airline is one holding and reporting under the same DOT certificate regardless of its code, name, or holding company/corporation. |
| IATA_CODE_Reporting_Airline | Code assigned by IATA and commonly used to identify a carrier. As the same code may have been assigned to different carriers over time, the code is not always unique. For analysis, use the unique carrier code (`Reporting_Airline`). |
| Tail_Number | Tail number |
| Flight_Number_Reporting_Airline | Flight number |

### Origin

| Field | Description |
|---|---|
| OriginAirportID | Origin airport, airport ID. An identification number assigned by US DOT to identify a unique airport. Use this field for airport analysis across a range of years because an airport can change its airport code and airport codes can be reused. |
| OriginAirportSeqID | Origin airport, airport sequence ID. An identification number assigned by US DOT to identify a unique airport at a given point in time. Airport attributes, such as airport name or coordinates, may change over time. |
| OriginCityMarketID | Origin airport, city market ID. An identification number assigned by US DOT to identify a city market. Use this field to consolidate airports serving the same city market. |
| Origin | Origin airport |
| OriginCityName | Origin airport, city name |
| OriginState | Origin airport, state code |
| OriginStateFips | Origin airport, state FIPS |
| OriginStateName | Origin airport, state name |
| OriginWac | Origin airport, World Area Code |

### Destination

| Field | Description |
|---|---|
| DestAirportID | Destination airport, airport ID. An identification number assigned by US DOT to identify a unique airport. Use this field for airport analysis across a range of years because an airport can change its airport code and airport codes can be reused. |
| DestAirportSeqID | Destination airport, airport sequence ID. An identification number assigned by US DOT to identify a unique airport at a given point in time. Airport attributes, such as airport name or coordinates, may change over time. |
| DestCityMarketID | Destination airport, city market ID. An identification number assigned by US DOT to identify a city market. Use this field to consolidate airports serving the same city market. |
| Dest | Destination airport |
| DestCityName | Destination airport, city name |
| DestState | Destination airport, state code |
| DestStateFips | Destination airport, state FIPS |
| DestStateName | Destination airport, state name |
| DestWac | Destination airport, World Area Code |

### Departure performance

| Field | Description |
|---|---|
| CRSDepTime | CRS departure time (local time: hhmm) |
| DepTime | Actual departure time (local time: hhmm) |
| DepDelay | Difference in minutes between scheduled and actual departure time. Early departures show negative numbers. |
| DepDelayMinutes | Difference in minutes between scheduled and actual departure time. Early departures set to 0. |
| DepDel15 | Departure delay indicator, 15 minutes or more (1 = Yes) |
| DepartureDelayGroups | Departure delay intervals, every 15 minutes from `< -15` to `> 180` |
| DepTimeBlk | CRS departure time block, hourly intervals |
| TaxiOut | Taxi out time, in minutes |
| WheelsOff | Wheels off time (local time: hhmm) |

### Arrival performance

| Field | Description |
|---|---|
| WheelsOn | Wheels on time (local time: hhmm) |
| TaxiIn | Taxi in time, in minutes |
| CRSArrTime | CRS arrival time (local time: hhmm) |
| ArrTime | Actual arrival time (local time: hhmm) |
| ArrDelay | Difference in minutes between scheduled and actual arrival time. Early arrivals show negative numbers. |
| ArrDelayMinutes | Difference in minutes between scheduled and actual arrival time. Early arrivals set to 0. |
| ArrDel15 | Arrival delay indicator, 15 minutes or more (1 = Yes) |
| ArrivalDelayGroups | Arrival delay intervals, every 15 minutes from `< -15` to `> 180` |
| ArrTimeBlk | CRS arrival time block, hourly intervals |

### Cancellations and diversions

| Field | Description |
|---|---|
| Cancelled | Cancelled flight indicator (1 = Yes) |
| CancellationCode | Specifies the reason for cancellation |
| Diverted | Diverted flight indicator (1 = Yes) |

### Flight summaries

| Field | Description |
|---|---|
| CRSElapsedTime | CRS elapsed time of flight, in minutes |
| ActualElapsedTime | Elapsed time of flight, in minutes |
| AirTime | Flight time, in minutes |
| Flights | Number of flights |
| Distance | Distance between airports (miles) |
| DistanceGroup | Distance intervals, every 250 miles, for flight segment |

### Cause of delay

| Field | Description |
|---|---|
| CarrierDelay | Carrier delay, in minutes |
| WeatherDelay | Weather delay, in minutes |
| NASDelay | National Air System delay, in minutes |
| SecurityDelay | Security delay, in minutes |
| LateAircraftDelay | Late aircraft delay, in minutes |

### Gate return information at origin airport

| Field | Description |
|---|---|
| FirstDepTime | First gate departure time at origin airport |
| TotalAddGTime | Total ground time away from gate for gate return or cancelled flight |
| LongestAddGTime | Longest time away from gate for gate return or cancelled flight |

### Diverted airport information

| Field | Description |
|---|---|
| DivAirportLandings | Number of diverted airport landings |
| DivReachedDest | Diverted flight reaching scheduled destination indicator (1 = Yes) |
| DivActualElapsedTime | Elapsed time of diverted flight reaching scheduled destination, in minutes. The `ActualElapsedTime` column remains NULL for all diverted flights. |
| DivArrDelay | Difference in minutes between scheduled and actual arrival time for a diverted flight reaching scheduled destination. The `ArrDelay` column remains NULL for all diverted flights. |
| DivDistance | Distance between scheduled destination and final diverted airport (miles). Value will be 0 for a diverted flight reaching scheduled destination. |

### Per-diversion fields (`Div1` to `Div5`)

The same eight fields repeat for each diverted landing, where `n` is 1 to 5 (40 columns in total).

| Field | Description |
|---|---|
| Div`n`Airport | Diverted airport code `n` |
| Div`n`AirportID | Airport ID of diverted airport `n`. Airport ID is a unique key for an airport. |
| Div`n`AirportSeqID | Airport sequence ID of diverted airport `n`. Unique key for time-specific information for an airport. |
| Div`n`WheelsOn | Wheels on time (local time: hhmm) at diverted airport code `n` |
| Div`n`TotalGTime | Total ground time away from gate at diverted airport code `n` |
| Div`n`LongestGTime | Longest ground time away from gate at diverted airport code `n` |
| Div`n`WheelsOff | Wheels off time (local time: hhmm) at diverted airport code `n` |
| Div`n`TailNum | Aircraft tail number for diverted airport code `n` |