# Domain Model

Entities:

User
- id
- email
- name
- role
- reputation_score

Thread
- id
- title
- body
- country
- city
- tags
- author_id
- created_at

Answer
- id
- thread_id
- author_id
- body
- upvotes
- is_accepted

GuideArticle
- id
- country
- city
- category
- title
- content
- last_updated

CatalogBusiness
- id
- type
- name
- description
- country
- city
- verified

Review
- id
- business_id
- user_id
- rating
- content

Badge
- id
- type
- criteria

Relations:
- User → Thread (1:N)
- Thread → Answer (1:N)
- Business → Review (1:N)

Important:
Entities != ORM models