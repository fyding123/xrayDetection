from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


# Define the database URL (adjust with your credentials)
username = "root"
password = "2#ProjectHash$"
host = "172.236.192.185"
#host = "localhost"
database = "vpn_trow"
DATABASE_URL = f"mysql+mysqlconnector://{username}:{password}@{host}/{database}"

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL, echo=False)

# Define session factory
Session = sessionmaker(bind=engine)

# Define the base for declarative models
BaseModel = declarative_base()

# new user sql database give permission to the user
# GRANT ALL PRIVILEGES ON *.* TO 'root'@'localhost' WITH GRANT OPTION;
# FLUSH PRIVILEGES;

# existing user
# ALTER USER 'root'@'localhost' IDENTIFIED BY '2Test1234';
# FLUSH PRIVILEGES;
