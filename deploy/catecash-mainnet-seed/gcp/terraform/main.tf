locals {
  node_tag = "${var.resource_prefix}-node"
  labels = {
    network = "catecash-mainnet"
    role    = "node"
  }
}

resource "google_compute_network" "node" {
  name                    = "${var.resource_prefix}-vpc"
  auto_create_subnetworks = false
  routing_mode            = "REGIONAL"
}

resource "google_compute_subnetwork" "node" {
  name          = "${var.resource_prefix}-usw1"
  region        = var.region
  network       = google_compute_network.node.id
  ip_cidr_range = var.subnet_cidr
}

resource "google_compute_address" "node" {
  name         = "${var.resource_prefix}-ip"
  region       = var.region
  address_type = "EXTERNAL"
  network_tier = "PREMIUM"
}

resource "google_compute_firewall" "p2p" {
  name          = "${var.resource_prefix}-p2p"
  network       = google_compute_network.node.name
  direction     = "INGRESS"
  priority      = 1000
  target_tags   = [local.node_tag]
  source_ranges = ["0.0.0.0/0"]

  allow {
    protocol = "tcp"
    ports    = ["34333"]
  }
}

resource "google_compute_firewall" "ssh" {
  name          = "${var.resource_prefix}-ssh"
  network       = google_compute_network.node.name
  direction     = "INGRESS"
  priority      = 1000
  target_tags   = [local.node_tag]
  source_ranges = var.ssh_source_cidrs

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }
}

resource "google_compute_disk" "state" {
  name   = "${var.resource_prefix}-state"
  zone   = var.zone
  type   = "pd-balanced"
  size   = var.state_disk_size_gb
  labels = local.labels

  lifecycle {
    prevent_destroy = true
  }
}

resource "google_compute_instance" "node" {
  name         = var.instance_name
  machine_type = var.machine_type
  zone         = var.zone
  tags         = [local.node_tag]
  labels       = local.labels

  boot_disk {
    auto_delete = true

    initialize_params {
      image = "debian-cloud/debian-12"
      size  = var.boot_disk_size_gb
      type  = "pd-balanced"
    }
  }

  attached_disk {
    source      = google_compute_disk.state.self_link
    device_name = "catecash-seed-state"
    mode        = "READ_WRITE"
  }

  network_interface {
    subnetwork = google_compute_subnetwork.node.id

    access_config {
      nat_ip       = google_compute_address.node.address
      network_tier = "PREMIUM"
    }
  }

  metadata = {
    ssh-keys               = "${var.ssh_username}:${trimspace(file(pathexpand(var.ssh_public_key_path)))}"
    block-project-ssh-keys = "TRUE"
    enable-oslogin         = "FALSE"
    startup-script         = file("${path.module}/startup.sh")
  }

  # This identity has no project roles. Never attach the Terraform deployer
  # service account or a privileged default Compute Engine service account.
  service_account {
    email  = var.vm_service_account_email
    scopes = ["cloud-platform"]
  }

  scheduling {
    automatic_restart   = true
    on_host_maintenance = "MIGRATE"
  }

  depends_on = [google_compute_firewall.p2p, google_compute_firewall.ssh]
}
