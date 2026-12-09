# PathCarys-PlacementPortal
### A Placement Portal for the Insituitions
A centralized placement portal designed for institutes to manage student placement drives through a web interface.</br>
It provides the structured interaction between students,institutes,campany recruters while placement drive processes. 
#### This is the project of MAD-1 (MADI-cs2003)

## The Actors are :
| Actor| Role |
| ----- | ---- |
|Institute Placement cell (Admin) | Super user ,manages the platform |
| Student | Primary end user , Applies for placement drives |
|Company | manages placement drives , manages job postings |

## Features Provided to Actors : 

#### Admin (Institute Placement Cell)
- Admin is the pre-existing superuser of the application.
- approve or reject company registrations.
- approve or reject placement drives created by companies.
- view and manage all students, companies, and placement drives.
- edit, delete or blacklist students and companies if required.
- search students or companies by name or ID.

#### Company
- register and create a company profile.
- log in only after admin approval.
- create placement drives (placement drive can have multiple job positions).
- view student applications for their drives.
- shortlist students and update application status.

#### Student
- register, log in, and update their profile.
- view approved placement drives.
- apply for placement drives(only one application for one placement drive).
- view application status and placement history.

### Technologies used :
| Category | technology |
| ----- | ---- |
| Backend | Python , Flask|
| Fronend | HTML , CSS ,Bootstrap ,Jinja2 |
| Database | SQLite |
