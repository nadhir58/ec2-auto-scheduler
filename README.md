# EC2 Auto Start/Stop Scheduler

Automatically start and stop Amazon EC2 instances based on their tags using AWS Lambda and Amazon EventBridge Scheduler. This project helps reduce AWS costs by shutting down development instances outside of working hours.

## Architecture

![Architecture](ec2_auto_shutdown_figure2.png)

The flow is simple:
- **Amazon EventBridge Scheduler** triggers the Lambda functions based on a cron schedule
- **AWS Lambda** runs the Python code that calls the EC2 API
- **AWS IAM Role** gives Lambda the permission to start and stop EC2 instances
- **Tags** are used to identify which instances to target

## How It Works

| Time | Action | Lambda Function |
|---|---|---|
| Every day at 7:45 AM | Starts all EC2 instances tagged `env=dev` | `start_ec2` |
| Every day at 7:00 PM | Stops all EC2 instances tagged `env=dev` | `stop_ec2` |

Only instances with the tag `env=dev` are affected. Production and staging instances are never touched.

## Project Structure

```
├── start_ec2.py                  → Lambda function to start dev instances
├── stop_ec2.py                   → Lambda function to stop dev instances
├── ec2_auto_shutdown_figure2.png → Architecture diagram
└── README.md
```

## Setup Guide

### Step 1 — Tag your EC2 instances

For every EC2 instance you want to auto start/stop, add this tag:

- **Key**: `env`
- **Value**: `dev`

### Step 2 — Create the Lambda functions

Repeat these steps for both `stop_ec2` and `start_ec2`:

1. Go to **AWS Lambda** → Click **Create function**
2. Choose **Author from scratch**
3. Set **Function name**: `stop_ec2` or `start_ec2`
4. Set **Runtime**: `Python 3.12`
5. Click **Create function**
6. In the code editor, paste the content of the corresponding `.py` file
7. Click **Deploy**

### Step 3 — Configure each Lambda function

For both Lambda functions:

**Environment Variables:**
1. Go to **Configuration** → **Environment variables** → **Edit**
2. Add:
   - Key: `TARGET_ENV`
   - Value: `dev`
3. Click **Save**

**IAM Permissions:**
1. Go to **Configuration** → **Permissions**
2. Click the **Role name** link to open IAM
3. Click **Add permissions** → **Attach policies**
4. Search for `AmazonEC2FullAccess` and attach it

**Timeout:**
1. Go to **Configuration** → **General configuration** → **Edit**
2. Set **Timeout** to `10 seconds`
3. Click **Save**

### Step 4 — Create EventBridge Schedules

Repeat these steps for both schedules:

1. Go to **Amazon EventBridge** → Click **Schedules** → **Create schedule**

**For the stop schedule:**
- **Name**: `stop-ec2-schedule`
- **Schedule type**: Recurring schedule
- **Schedule pattern**: Cron-based schedule
- **Cron expression**: `0 19 * * ? *` (every day at 7:00 PM)
- **Flexible time window**: Off
- **Target**: AWS Lambda → `stop_ec2`

**For the start schedule:**
- **Name**: `start-ec2-schedule`
- **Schedule type**: Recurring schedule
- **Schedule pattern**: Cron-based schedule
- **Cron expression**: `45 7 * * ? *` (every day at 7:45 AM)
- **Flexible time window**: Off
- **Target**: AWS Lambda → `start_ec2`

> **Note on cron expressions:** AWS EventBridge cron has 6 fields: `Minutes Hours Day-of-month Month Day-of-week Year`. The `?` is required in either Day-of-month or Day-of-week — you cannot specify both at the same time.

### Step 5 — Verify

Once everything is set up:
- At **7:45 AM** all EC2 instances tagged `env=dev` will automatically start
- At **7:00 PM** all EC2 instances tagged `env=dev` will automatically stop
- Instances tagged `env=prod` or `env=staging` are never affected

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `TARGET_ENV` | The environment tag value to target | `dev` |

## Extending to Other Environments

To also schedule `staging` instances, create two more Lambda functions with `TARGET_ENV=staging` and two more EventBridge schedules pointing to them. No code changes needed.

## Requirements

- AWS Account
- Python 3.12
- IAM permissions: `AmazonEC2FullAccess`
