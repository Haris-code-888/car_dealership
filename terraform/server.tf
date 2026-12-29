data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

resource "aws_instance" "server" {
  #checkov:skip=CKV_AWS_135:m7i-flex is always EBS optimized and setting it would replace the server
  #checkov:skip=CKV_AWS_88:Public IP avoids the cost of a NAT gateway; only port 80 is open, to one IP
  #checkov:skip=CKV_AWS_126:Detailed monitoring costs extra and Prometheus already collects metrics
  ami                         = data.aws_ssm_parameter.ubuntu.insecure_value
  instance_type               = "m7i-flex.large"
  subnet_id                   = aws_subnet.public.id
  vpc_security_group_ids      = [aws_security_group.server.id]
  associate_public_ip_address = true
  iam_instance_profile        = aws_iam_instance_profile.server.name

  user_data = <<-SCRIPT
    #!/bin/bash
    curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION="v1.36.8+k3s1" sh -
  SCRIPT

  # Require IMDSv2 and stop pods from reading the server's AWS credentials
  metadata_options {
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    volume_size = 30
    volume_type = "gp3"
    encrypted   = true
  }

  # A newer Ubuntu image must not replace a running server
  lifecycle {
    ignore_changes = [ami]
  }

  # The install script needs internet access at first boot
  depends_on = [aws_route_table_association.public]
}