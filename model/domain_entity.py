from datetime import datetime, timezone
import json
from typing import List
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from model.enum_class import STATUS
from model.database_config import BaseModel, Session


# Define the Domain class mapped to a database table
class Domain_entity(BaseModel):
    __tablename__ = "domains"  # Table name in the database

    # Define columns (attributes) for the table
    id = Column(Integer, primary_key=True, autoincrement=True)  # Primary key
    domain_name = Column(String(100), unique=True, nullable=False, index=True)
    category = Column(String(20))
    datetime = Column(DateTime)
    status = Column(String(50), default=None)
    registered = Column(Boolean, default=True)
    charge_amount = Column(String(10), default=None)
    domain_id = Column(String(30))
    order_id = Column(String(30))
    transaction_id = Column(String(30))
    source = Column(String(50))
    txt= Column(String(250) )
    acme_domain = Column(String(250))
    deploy_dest = Column(String(20))

    def __init__(
        self,
        category: str = None,
        source: str = None,
        domain_name: str = None,
        status: str = None,
        registered: bool = None,
        charge_amount: str = None,
        domain_id: str = None,
        order_id: str = None,
        transaction_id: str = None,
        txt:str = None,
        acme_domain:str=None,
        deploy_dest:str=None
    ):
        self.category = category
        self.domain_name = domain_name
        self.status = status
        self.registered = (
            registered  # registered value passed from namespace register api.
        )
        self.datetime = datetime.now(timezone.utc)
        self.charge_amount = charge_amount
        self.domain_id = domain_id
        self.order_id = order_id
        self.transaction_id = transaction_id
        self.source = source
        self.txt = txt
        self.acme_domain = acme_domain
        self.deploy_dest = deploy_dest

    def __repr__(self):
        return json.dumps(
            {
                "id": self.id,
                "category": self.category,
                "domain_name": self.domain_name,
                "registered": self.registered,
                "charge_amount": self.charge_amount,
                "domain_id": self.domain_id,
                "order_id": self.order_id,
                "transaction_id": self.transaction_id,
                "datetime": self.datetime.isoformat() if self.datetime else None,
                "status": self.status,
                "source": self.source,
                "txt":self.txt,
                "acme_domain":self.acme_domain,
                "deploy_dest":self.deploy_dest
            }
        )

    def to_dict(self):
        return {
            "id": self.id,
            "category": self.category,
            "domain_name": self.domain_name,
            "registered": self.registered,
            "charge_amount": self.charge_amount,
            "domain_id": self.domain_id,
            "order_id": self.order_id,
            "transaction_id": self.transaction_id,
            "datetime": self.datetime.isoformat() if self.datetime else None,
            "status": self.status,
            "source": self.source,
            "txt":self.txt,
            "acme_domain":self.acme_domain,
            "deploy_dest":self.deploy_dest
        }

    @classmethod
    def update(cls, domain_name: int, update_data: dict) -> bool:
        session = Session()
        try:
            instance = session.query(cls).filter_by(domain_name=domain_name).first()
            if instance:
                for key, value in update_data.items():
                    if hasattr(instance, key) and value is not None:
                        setattr(instance, key, value)
                instance.datetime = datetime.now(
                    timezone.utc
                ) # Update the Datetime
                session.commit()
                return True
            else:
                print(f"No instance found with ID {id}")
                return False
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
                session.query(Domain_entity)
                .filter(Domain_entity.domain_name == domain_name)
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

    @classmethod
    def query_domains(cls, status: STATUS = None, dest:str = None) -> List | None:
        # Create an instance of the session
        session = Session()
        try:
            # Query domains
            domains = (
                session.query(Domain_entity)
                .filter(Domain_entity.status == status.value).filter(Domain_entity.deploy_dest == dest)
                .all()
            )
            if domains:
                return [json.loads(repr(domain)) for domain in domains]
            return None
        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes on error
            print(f"Error occurred: {e}")  # Log the exception
            return None
        finally:
            session.close()  # Always close the session

 
    @classmethod
    def get_online_domains(cls, dest:str) -> List | None:
        return cls.query_domains(STATUS.ONLINE, dest)
    
    # class given_Domain:
