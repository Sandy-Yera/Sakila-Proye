SET PAGESIZE 50
COLUMN FIRST_NAME FORMAT A12
COLUMN LAST_NAME FORMAT A12
SELECT a.first_name, a.last_name
FROM   film f
JOIN   film_actor fa ON fa.film_id = f.film_id
JOIN   actor a       ON a.actor_id = fa.actor_id
WHERE  f.title = 'ACADEMY DINOSAUR'
ORDER  BY a.last_name;
