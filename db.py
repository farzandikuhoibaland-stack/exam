import asyncpg
from dotenv import load_dotenv
import os


load_dotenv()
conn = None


async def connet():
    global conn
    try:
     conn = await asyncpg.create_pool(
        database = os.getenv('d'),
        password = os.getenv('p'),
        user = os.getenv('u'),
        host = 'localhost',
        port = 5432)
     print('connected')
    except Exception as e:
       print('connection failed: ', e)


async def create_tables():
   try:
    await conn.execute('''create table if not exists cars(
                      id serial primary key,
                      model varchar(255) not null,
                      price_per_day int not null check(price_per_day > 0));

                      create table if not exists rents(
                      id serial primary key,
                      tg_id bigint not null,
                      car_id int references car(id) on delete cascade,
                      full_name varchar(255) not null,
                      days int not null (days between 1 and 30));''')
    print('tables are created')
   except Exception as e:
      print('smth went wrong: ', e)



async def add_car(model, price_per_day):
   try:
      await conn.execute('''insert into cars(model, price_per_day) values($1, $2)''', model, price_per_day)
      print('car has been added')
      return True
   except Exception as e:
      print('smth went wrong: ', e)
      return False



async def show_cars():
   try:
      return await conn.fetch('''select * from cars''')
   except Exception as e:
      print('smth went wrong: ', e)
      return []



async def get_car(car_id):
   try:
      return await conn.fetchrow('''select * from cars where id = $1,''', car_id)
   except Exception as e:
      print('smth went wrong: ', e)
      return None
   
   

async def add_to_my_list( price_per_day, tg_id, car_id, full_name, days):
   try:
      await conn.execute('''insert into rents(tg_id, car_id, full_name, days) values($1, $2, $3, $4)''', tg_id, car_id, full_name, days)
      print('added to ur list')
      return f'total amount of payment {price_per_day * days}'
   except Exception as e:
      print('smth went wrong: ', e)
      return None
   

   

async def show_my_list(tg_id):
   try:
      await conn.fetch('''select r.id, r.car_id, r.full_name, r.days, c.model, c.price_per_day from rents r 
                       join cars c on r.car_id = c.id 
                       where r.tg_id = $1
                       order by tg_id''', tg_id)
   except Exception as e:
      print('smth went wrong: ', e)
      return []


async def remove_from_list(rent_id, tg_id):
   try:
      await conn.execute('''delete from rents where id=$1, tg_id = $2''', rent_id, tg_id)
      print('car has been deleted')
      return True
   except Exception as e:
      print('smth went wrong: ', e)
      return False
   
