
#from browser to sql
Client (curl / browser)
   │  HTTP POST /policies {home_id, coverage_amount}
   ▼
routes/       (parses HTTP, opens session, catches errors → HTTP codes)
   │  PolicyCreate
   ▼
services/     (checks rules, calculates premium)
   │  home_id / Policy object
   ▼
repositories/ (builds SELECT/INSERT, runs via session)
   │  SQL via PyMySQL
   ▼
MySQL (teamdb)

#browser is asking for info from db
Client (curl / browser)
   │  HTTP GET /policies/1
   ▼
routes/       (extracts policy_id=1 from URL, opens session)
   │  policy_id: int
   ▼
services/     (requests policy; raises LookupError if None)
   │  policy_id: int
   ▼
repositories/ (builds SELECT ... JOIN homes ... JOIN homeowners)
   │  SQL via PyMySQL
   ▼
MySQL (teamdb)
   │  raw row bytes (policy + home + homeowner)
   ▼
repositories/ (.unique().scalar_one_or_none() → Policy ORM object)
   │  Policy object (with .home & .home.homeowner loaded)
   ▼
services/     (verifies it exists, returns Policy object)
   │  Policy object
   ▼
routes/       (Pydantic Read schema with from_attributes=True → JSON)
   │  HTTP 200 OK {id, coverage_amount, premium, status, ...}
   ▼
Client (curl / browser)
