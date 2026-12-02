output "instance_name" {
  value = google_compute_instance.node.name
}

output "zone" {
  value = google_compute_instance.node.zone
}

output "external_ip" {
  value = google_compute_address.node.address
}

output "state_disk_name" {
  value = google_compute_disk.state.name
}

output "ssh_username" {
  value = var.ssh_username
}
