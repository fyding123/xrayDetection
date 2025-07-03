import json
from typing import Dict, TypeVar
from datetime import datetime, timezone
from sqlalchemy import Column, Float, Integer, String, DateTime
from sqlalchemy.exc import SQLAlchemyError
from model.enum_class import STATUS, DigitalRegion, LinodeRegion
from model.database_config import BaseModel, Session

SelfType = TypeVar("SelfType", bound="Inventory_entity")


# Define the Instance model
class Inventory_entity(BaseModel):
    __tablename__ = "inventory"
    id = Column(Integer, primary_key=True)
    instance_id = Column(Integer)
    vip = Column(Integer)
    ipv4 = Column(String(32))
    tx = Column(Float, default = 0)
    rx = Column(Float, default = 0)
    cpu_load = Column(Float)
    region = Column(String(50))
    country = Column(String(50))
    city = Column(String(50))
    load_base = Column(Integer, default=1000000)
    memory_usage = Column(Float)
    disk_usage = Column(Float)
    type = Column(String(50))
    status = Column(String(50))
    status_from_source = Column(String(50))
    source = Column(String(50))
    timestamp = Column(DateTime)
    ###########################################
    vcpus = Column(Integer)
    label = Column(String(255))
    created = Column(DateTime, default=datetime.now(timezone.utc))
    ipv6 = Column(String(255))
    image = Column(String(255))
    disk = Column(Integer)
    memory = Column(Integer)
    gpus = Column(Integer)
    transfer = Column(Integer)
    host_uuid = Column(String(255))
    lke_cluster_id = Column(String(255), nullable=True)
    datetime = Column(DateTime, default=datetime.now(timezone.utc))

    # Relationship to `Instances_running_entity`
    # running = relationship('Instances_running_entity', back_populates='instance', uselist=False)

    # Many-to-many relationship with Entity
    # domains = relationship('Domain_entity', secondary=Domain_Instance_Association, back_populates='instances')

    def __repr__(self):
        _datetime = self.created.isoformat() if self.created else None
        return json.dumps(
            {
                "id": self.id,
                "instance_id": self.instance_id,
                "status": self.status,
                "vip": self.vip,
                "region": self.region,
                "country": self.country,
                "city": self.city,
                "tx": self.tx,
                "rx": self.rx,
                "cpu_load": self.cpu_load,
                "memory_usage": self.memory_usage,
                "disk_usage": self.disk_usage,
                "timestamp":self.timestamp.isoformat() if self.timestamp else None,
                "load_base": self.load_base,
                "status_from_source": self.status_from_source,
                "ipv4": self.ipv4,
                "created": _datetime,
                "source": self.source,
            }
        )

    # do not use id and status. it is used by our own system.
    @classmethod
    def from_dict(cls, data):
        """Alternative constructor to initialize an Instance from a dictionary."""
        return cls(
            instance_id=data["id"],
            label=data["label"],
            status_from_source=data["status"],
            created=data["created"],
            type=data["type"],
            ipv4=data["ipv4"][0],
            ipv6=data["ipv6"],
            image=data["image"],
            region=data["region"],
            disk=data["specs"]["disk"],
            memory=data["specs"]["memory"],
            vcpus=data["specs"]["vcpus"],
            gpus=data["specs"]["gpus"],
            transfer=data["specs"]["transfer"],
            host_uuid=data["host_uuid"],
            lke_cluster_id=data["lke_cluster_id"],
        )

    @classmethod
    def upsert(
        cls,
        data: dict,
        source: str,
        region: str,
        vip: int = None,
        country: str = None,
        city: str = None,
        load_base: int = 1000000,
    ) -> bool:
        session = Session()
        try:
            ipaddress = data["ipv4"][0]
            instance_found = session.query(cls).filter_by(ipv4=ipaddress).first()
            if instance_found:
                instance_found.source = source
                instance_found.region = region
                instance_found.vip = vip
                instance_found.city = city
                instance_found.load_base = load_base
            else:
                instance = cls.from_dict(data)
                instance.status = STATUS.INSTANCE_READY_FROM_PROVIDER.value
                instance.source = source
                instance.region = region
                if vip is not None:
                    instance.vip = vip
                if load_base is not None:
                    instance.load_base = load_base
                if country is not None:
                    instance.country = country
                if city is not None:
                    instance.city = city
                session.add(instance)
            session.commit()
            return True
        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes if an error occurs
            print(f"An error occurred during the insert operation: {e}")
            return False
        finally:
            session.close()

    @classmethod
    def upsert_do(
        cls,
        instance: "Inventory_entity",
        source: str,
        region: str,
        vip:int = None,
        country: str = None,
        city: str = None,
        load_base: int = 1000000,
    ) -> bool:
        session = Session()
        try:
            ipaddress = instance.ipv4
            if ipaddress is not None:  # digital ocean doesn't give ip back right away
                instance_found = session.query(cls).filter_by(ipv4=ipaddress).first()
                if instance_found:
                    instance_found.source = source
                    instance_found.region = region
                    instance_found.vip = vip
                    instance_found.city = city
                    instance_found.load_base = load_base
                    session.commit()
                    return True
            else:
                instance_found = (
                    session.query(cls)
                    .filter_by(instance_id=instance.instance_id)
                    .first()
                )
                if instance_found:
                    return True
                instance.status = STATUS.INSTANCE_READY_FROM_PROVIDER.value
                instance.source = source
                instance.region = region
                if vip is not None:
                    instance.vip = vip
                if load_base is not None:
                    instance.load_base = load_base
                if country is not None:
                    instance.country = country
                if city is not None:
                    instance.city = city
                session.add(instance)
            session.commit()
            return True
        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes if an error occurs
            print(f"An error occurred during the insert operation: {e}")
            print("most case are the instance already exist in the database.")
            return False
        finally:
            session.close()

    @classmethod
    def upsert_instance(
        cls,
        instance: "Inventory_entity",
        source: str,
        region: str,
        vip: int = None,
        country: str = None,
        city: str = None,
        load_base: int = 1000000,
    ) -> bool:
        session = Session()
        try:
            ipaddress = instance.ipv4
            instance_found = session.query(cls).filter_by(ipv4=ipaddress).first()
            if instance_found:
                instance_found.source = source
                instance_found.region = region
                instance_found.vip = vip
                instance_found.city = city
                instance_found.load_base = load_base
            else:
                instance.status = STATUS.INSTANCE_READY_FROM_PROVIDER.value
                instance.source = source
                instance.region = region
                if vip is not None:
                    instance.vip = vip
                if load_base is not None:
                    instance.load_base = load_base
                if country is not None:
                    instance.country = country
                if city is not None:
                    instance.city = city
                session.add(instance)
            session.commit()
            return True
        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes if an error occurs
            print(f"An error occurred during the insert operation: {e}")
            return False
        finally:
            session.close()

    @classmethod
    def upInsert_manual(
        cls,
        source: str,
        ipv4: str,
        vip: int,
        region: str,
        country,
        city,
        load_base: int = 1000000,
    ) -> bool:
        session = Session()
        try:
            instance_found = session.query(cls).filter_by(ipv4=ipv4).first()
            if instance_found:
                instance_found.source = source
                instance_found.region = region
                instance_found.vip = vip
                instance_found.city = city
                instance_found.load_base = load_base
            else:
                instance = Inventory_entity()
                instance.source = source
                instance.ipv4 = ipv4
                instance.vip = vip
                instance.load_base = load_base
                instance.region = region
                instance.country = country
                instance.city = city
                instance.status = STATUS.INSTANCE_READY_FROM_PROVIDER.value
                instance.datetime = datetime.now(
                    timezone.utc
                )  # Update the Datetime
                session.add(instance)
            session.commit()
            return True
        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes if an error occurs
            print(f"An error occurred during the upInsert_manual operation: {e}")
            return False
        finally:
            session.close()

    @classmethod
    def add_linode(
        cls, instance: "Inventory_entity", ln_region: LinodeRegion, vip: int
    ) -> bool:
        cls.upsert_instance(
            instance,
            source="linode",
            vip=vip,
            region=ln_region.region,
            country=ln_region.country,
            city=ln_region.city,
        )

    @classmethod
    def add_do(
        cls, instance: "Inventory_entity", do_region: DigitalRegion, vip: int
    ) -> bool:
        return cls.upsert_do(
            instance,
            source="do",
            region=do_region.region,
            country=do_region.country,
            city=do_region.city,
            vip=vip,
        )

    @classmethod
    def update(cls, instance_id: int, update_data: dict) -> bool:
        session = Session()
        try:
            instance = session.query(cls).filter_by(instance_id=instance_id).first()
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
    def update_by_ipaddress(cls, given_ipv4: str, update_data: dict) -> bool:
        session = Session()
        try:
            instance = session.query(cls).filter_by(ipv4=given_ipv4).first()
            if instance:
                for key, value in update_data.items():
                    if hasattr(instance, key) and value is not None:
                        setattr(instance, key, value)
                instance.datetime = datetime.now(
                    timezone.utc
                )  # Update the Datetime
                session.commit()
                return True
            else:
                print(f"update_by_ipaddress: No instance {given_ipv4}")
                return False
        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes if an error occurs
            print(f"An error occurred during the update_by_ipaddress operation: {e}")
            return False
        finally:
            session.close()

    @classmethod
    def getInstance(cls, instance_id: int = None) -> Dict | None:
        """Reads one or all records from the database.

        If instance_id is provided, reads a specific record.
        Otherwise, reads all records.
        """
        session = Session()
        try:
            if instance_id:
                instance = session.query(cls).filter_by(instance_id=instance_id).first()
                if not instance:
                    return None
                return json.loads(repr(instance))
            else:
                instances = session.query(cls).all()
                if instances:
                    return [json.loads(repr(instance)) for instance in instances]
                else:
                    return None
        except SQLAlchemyError as e:
            print(f"An error occurred during the getInstance operation: {e}")
            return None
        finally:
            session.close()

    @classmethod
    def getInstance_by_ipaddress(cls, ipaddress: str) -> Dict | None:
        session = Session()
        try:
            if ipaddress:
                instance = session.query(cls).filter_by(ipv4=ipaddress).first()
                if not instance:
                    return None
                return json.loads(repr(instance))
            else:
                instances = session.query(cls).all()
                if instances:
                    return [json.loads(repr(instance)) for instance in instances]
                else:
                    return None
        except SQLAlchemyError as e:
            print(
                f"An error occurred during the getInstance_by_ipaddress operation: {e}"
            )
            return None
        finally:
            session.close()

    @classmethod
    def getInstance_by_category(cls, vip: int) -> Dict | None:
        session = Session()
        try:
            instances = session.query(cls).filter_by(vip=vip).all()
            if instances:
                return [json.loads(repr(instance)) for instance in instances]
            else:
                return None
        except SQLAlchemyError as e:
            print(
                f"An error occurred during the getInstance_by_category operation: {e}"
            )
            return None
        finally:
            session.close()

    @classmethod
    def get_instance_provider_ready(cls) -> Dict | None:
        session = Session()
        try:
            instances = (
                session.query(cls)
                .filter_by(status=STATUS.INSTANCE_READY_FROM_PROVIDER.value)
                .all()
            )
            if instances:
                return [json.loads(repr(instance)) for instance in instances]
            else:
                return None
        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes if an error occurs
            print(
                f"An error occurred during the get_instance_provider_ready operation: {e}"
            )
            return None
        finally:
            session.close()

    @classmethod
    def count_instance_provider_ready(cls) -> int:
        session = Session()
        try:
            return (
                session.query(cls)
                .filter_by(status=STATUS.INSTANCE_READY_FROM_PROVIDER.value)
                .count()
            )
        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes if an error occurs
            print(
                f"An error occurred during the count_instance_provider_ready operation: {e}"
            )
            return 0
        finally:
            session.close()

    @classmethod
    def getRunningInstance(cls) -> list[SelfType]:
        session = Session()
        try:
            instances = session.query(cls).filter_by(status_from_source="running").all()
            return instances
        except SQLAlchemyError as e:
            print(f"An error occurred during the read operation: {e}")
            return False
        finally:
            session.close()

    @classmethod
    def terminate(cls, instance_id: int) -> bool:
        session = Session()
        try:
            instance = session.query(cls).filter_by(instance_id=instance_id).first()
            if instance:
                instance.status = STATUS.TERMINATED.value
                session.commit()
                return True
            else:
                print(f"No instance found with ID {instance_id}")
                return True

        except SQLAlchemyError as e:
            session.rollback()  # Roll back any changes if an error occurs
            print(f"An error occurred during the deleteInstance operation: {e}")
            return False
        finally:
            session.close()
