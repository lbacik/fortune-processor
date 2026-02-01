create table documents
(
    fortune      text,
    file         varchar(255),
    index        integer,
    length       integer,
    language     varchar(5),
    fortune_hash varchar(128),
    embed        vector,
    id           serial
        constraint documents_pk
            primary key,

    created_at   timestamp default CURRENT_TIMESTAMP not null
);
