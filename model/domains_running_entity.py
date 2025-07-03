from datetime import datetime, timezone
import json
from typing import List
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import Column, Integer, String, DateTime
from model.enum_class import STATUS
from model.database_config import BaseModel, Session


# Define the Domain class mapped to a database table
class Domains_running_entity(BaseModel):
    __tablename__ = "Domains_running"  # Table name in the database

    # Define columns (attributes) for the table
    id = Column(Integer, primary_key=True, autoincrement=True)  # Primary key
    domain_name = Column(String(100), unique=True, nullable=False, index=True)
    dest = Column(String(20), unique=True, nullable=False, index=True)
    datetime = Column(DateTime)
    status = Column(String(50), default=None)
    blocked_pending_time = Column(DateTime)
    ping_web_fail_time = Column(DateTime)
    def __init__(
        self,
        domain_name: str = None,
        status: str = None,
        dest: str = None
    ):
        self.dest = dest
        self.domain_name = domain_name
        self.status = status
        self.datetime = datetime.now(timezone.utc)
    def __repr__(self):
        return json.dumps(
            {
                "id": self.id,
                "dest": self.dest,
                "domain_name": self.domain_name,
                "datetime": self.datetime.isoformat() if self.datetime else None,
                "status": self.status,
            }
        )

    def to_dict(self):
        return {
            "id": self.id,
            "dest": self.dest,
            "domain_name": self.domain_name,
            "datetime": self.datetime.isoformat() if self.datetime else None,
            "blocked_pending_time": self.blocked_pending_time.isoformat() if self.blocked_pending_time is not None else None,
            "ping_web_fail_time": self.ping_web_fail_time.isoformat() if self.ping_web_fail_time is not None else None,
            "status": self.status
        }

    @classmethod
    def upsert(cls, domain_name: int, dest:str, status:str) -> bool:
        session = Session()
        try:
            domain = session.query(cls).filter_by(domain_name=domain_name).first()
            if domain:
                if dest is not None:
                    domain.dest = dest
                if status is not None:
                    domain.status = status

                domain.datetime = datetime.now(
                    timezone.utc
                ) # Update the Datetime
                # if online then reset the time for block pending and ping fail.
                if status == STATUS.ONLINE.value:
                    domain.blocked_pending_time = None
                    domain.ping_web_fail_time  = None
                if(status == STATUS.BLOCKED_CONFIRMATION_PENDING.value and domain.blocked_pending_time is None):
                    domain.blocked_pending_time = datetime.now(timezone.utc)
                if(status == STATUS.PING_WEB_FAIL.value and domain.ping_web_fail_time is None):
                    domain.ping_web_fail_time = datetime.now(timezone.utc)
                session.commit()
                return True
            else:
                domain = Domains_running_entity()
                domain.domain_name = domain_name
                domain.dest = dest
                domain.status = status
                domain.datetime = datetime.now(
                    timezone.utc
                ) # Update the Datetime
                session.add(domain)
                session.commit()
                return True
            
        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes if an error occurs
            print(f"An error occurred during the update operation: {e}")
            return False
        finally:
            session.close()


    @classmethod
    def get_domain(cls, domain_name:str) -> List | None:
        # Create an instance of the session
        session = Session()
        try:
            # Query domains
            domain = (
                session.query(Domains_running_entity)
                .filter(Domains_running_entity.domain_name == domain_name)
                .first()
            )
            if domain:
                return json.loads(repr(domain))
            return None
        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes on error
            print(f"Error occurred: {e}")  # Log the exception
            return None
        finally:
            session.close()  # Always close the session
    
