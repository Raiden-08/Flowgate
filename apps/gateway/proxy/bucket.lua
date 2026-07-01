
-- FlowGate Token Bucket Rate Limiter
--
-- KEYS[1] -> Redis bucket key
--
-- ARGV[1] -> Bucket capacity
-- ARGV[2] -> Refill rate (tokens/sec)
-- ARGV[3] -> Current timestamp (milliseconds)
--
-- Returns:
--
-- {allowed, remaining_tokens

local bucket_key = KEYS[1]

local capacity = tonumber(ARGV[1])
local refill_rate = tonumber(ARGV[2])
local now = tonumber(ARGV[3])


-- Load current bucket state


local data = redis.call(
    "HMGET",
    bucket_key,
    "tokens",
    "last_refill"
)

local tokens = tonumber(data[1])
local last_refill = tonumber(data[2])


-- First request


if tokens == nil then

    tokens = capacity

    last_refill = now

end


-- Calculate elapsed time


local elapsed = now - last_refill

local refill = math.floor(
    (elapsed / 1000) * refill_rate
)


-- Add tokens


tokens = math.min(
    capacity,
    tokens + refill
)


-- Save new refill timestamp


if refill > 0 then

    last_refill = now

end


-- Consume one token


if tokens <= 0 then

    redis.call(
        "HMSET",
        bucket_key,
        "tokens",
        tokens,
        "last_refill",
        last_refill
    )

    redis.call(
        "PEXPIRE",
        bucket_key,
        60000
    )

    return {0, 0}

end

tokens = tokens - 1


-- Save bucket


redis.call(

    "HMSET",

    bucket_key,

    "tokens",

    tokens,

    "last_refill",

    last_refill

)

redis.call(

    "PEXPIRE",

    bucket_key,

    60000

)

return {

    1,

    tokens

}