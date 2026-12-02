variable "project_id" {
  description = "Existing Google Cloud project with billing and Compute Engine API enabled."
  type        = string
}

variable "region" {
  description = "Region for the subnet and reserved external IPv4 address."
  type        = string
  default     = "us-west1"
}

variable "zone" {
  description = "Zone for the VM and persistent state disk."
  type        = string
  default     = "us-west1-b"
}

variable "resource_prefix" {
  description = "Unique short prefix for the VPC, subnet, address, disk and firewall rules."
  type        = string
  default     = "catecash-seed"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{0,40}[a-z0-9]$", var.resource_prefix))
    error_message = "Use 2–42 lowercase letters, digits, or hyphens; start with a letter and end with a letter or digit."
  }
}

variable "instance_name" {
  description = "Globally unique name within the project for this Catecash VM."
  type        = string
}

variable "machine_type" {
  description = "Compute Engine machine type. e2-standard-2 matches the first GCP deployment."
  type        = string
  default     = "e2-standard-2"
}

variable "boot_disk_size_gb" {
  type    = number
  default = 20

  validation {
    condition     = var.boot_disk_size_gb >= 20
    error_message = "The Debian boot disk must be at least 20 GiB."
  }
}

variable "state_disk_size_gb" {
  type    = number
  default = 100

  validation {
    condition     = var.state_disk_size_gb >= 50
    error_message = "The persistent chain-state disk must be at least 50 GiB."
  }
}

variable "subnet_cidr" {
  type    = string
  default = "10.60.0.0/24"
}

variable "ssh_source_cidrs" {
  description = "Operator public IPv4 /32 CIDRs permitted to SSH to this VM."
  type        = list(string)

  validation {
    condition     = length(var.ssh_source_cidrs) > 0 && alltrue([for cidr in var.ssh_source_cidrs : can(cidrhost(cidr, 0)) && endswith(cidr, "/32")])
    error_message = "Provide at least one public operator IPv4 /32 CIDR."
  }
}

variable "ssh_username" {
  description = "Linux account created by the Google guest agent for the supplied SSH public key."
  type        = string
  default     = "catecash"
}

variable "ssh_public_key_path" {
  description = "Absolute path to an SSH PUBLIC key on the Terraform operator machine."
  type        = string

  validation {
    condition     = fileexists(pathexpand(var.ssh_public_key_path))
    error_message = "ssh_public_key_path must point to an existing public key file."
  }
}

variable "vm_service_account_email" {
  description = "Existing dedicated VM service account with no project IAM roles. The Terraform caller needs Service Account User on it."
  type        = string

  validation {
    condition     = can(regex("^[^@]+@[^@]+\\.iam\\.gserviceaccount\\.com$", var.vm_service_account_email))
    error_message = "Provide an existing service account email."
  }
}
