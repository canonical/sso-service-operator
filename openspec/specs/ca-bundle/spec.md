# ca-bundle Specification

## Purpose

Some endpoints that the service calls have a certificate from a local certificate authority. The workload then needs the certificate of that authority. This capability says how the charm gets the CA certificates over `receive-ca-cert`, how it puts them in the workload, and when it restarts the service.

Key decisions:

- **The charm keeps a copy of the CA bundle that it applied**. The charm acts only when the CA bundle of the relations differs from the copy.
- **One read in a hook**. Both reconciliations of a hook then use the same CA bundle.
- **The library of the interface reads the certificates, and the charm adds the older form**. A provider that uses the older form sends unit data. The library reads that form only in part: JSON values, and one unit.
- **The library is version 1.1.1 or later**. An earlier version takes a unit out of the relation when it reads unit data, and it reads before the charm. With it, the charm read no certificate of a provider with one unit.
- **The charm uses the events of the relation, and not the events of the library**. The library sends its event only when the certificates that it reads change. Thus it sends no event for a change of PEM text.
- **The comparison is byte for byte**. As text, a bundle with CRLF line ends never equals its copy.
- **A failed update puts the copy back**. The next reconciliation then finds the difference and tries again.
- **The charm applies the CA bundle only in a hook that plans the service**. The service never loads a file that the charm pushes without a restart.
- **A changed file restarts the service**. The service is a Go program and loads the system certificates one time.
- **A workload container that restarted gets the file again**, because such a container lost the file that the charm pushed.

Non-goals:

- A status for a CA bundle that the charm did not apply.
- A check of the certificates.
- Certificates for the listeners of the service.
- Client certificates.

## Requirements
### Requirement: The CA bundle from the relation
The charm SHALL build the CA bundle from all the `receive-ca-cert` relations (interface `certificate_transfer`). The relation is optional. The CA bundle holds the `certificates` in the application data of each provider, and the certificates of the older form (see the next requirement). The charm does not read a relation that is being removed. The charm removes duplicates, sorts the certificates and joins them with a line feed.

#### Scenario: 2 providers send the same certificate
- **WHEN** 2 providers send the same certificate in their application data
- **THEN** the CA bundle has that certificate one time

### Requirement: The older form of the certificates
A provider that did not write `version` as `1` in its application data uses the older form. From such a provider, the CA bundle SHALL also hold these certificates:

- The `ca` in the data of each unit. The value is JSON or the PEM text itself.
- The `chain` in the data of one unit, when its values are JSON and the provider has no `certificates`.

The charm SHALL read no unit data of a provider that wrote `version` as `1`. Such a provider can leave old unit data behind.

#### Scenario: A provider with one unit that uses the older form
- **WHEN** a `relation-changed` hook of `receive-ca-cert` runs for a provider with one unit that sends unit data only
- **THEN** the CA bundle has the `ca` and the `chain` of that unit, in that hook and in a hook of another kind
- **AND** the service does not restart when the unit sent the same certificates before

#### Scenario: A provider renews a certificate that it sends as PEM text
- **WHEN** a unit of a provider changes the PEM text of its `ca` and the `relation-changed` hook runs
- **THEN** the charm starts its usual sequence in that hook with the new CA bundle

#### Scenario: A provider that moved to application data
- **WHEN** a provider wrote `version` as `1` and no certificate in its application data, and the data of its unit still has a `ca`
- **THEN** the CA bundle does not have that `ca`

### Requirement: One read of the CA bundle in a hook
The charm SHALL read the CA bundle from the relations at most one time in a hook, and use that value for the whole hook.

#### Scenario: A hook that reconciles 2 times
- **WHEN** one hook runs the reconciliation 2 times and a provider sent its certificates as unit data
- **THEN** both reconciliations use the same CA bundle
- **AND** the service does not restart because of the second reconciliation

### Requirement: The charm applies a changed CA bundle
The charm SHALL keep a copy of the CA bundle that it last applied, in the file `/tmp/charm/charm-certificates.crt` of the charm container. The charm SHALL compare the CA bundle with the copy, byte for byte, in a reconciliation in which conditions 1 to 12 of `workload-service` are true. When they are equal, the charm does nothing. When they differ, the charm SHALL update the CA bundle (see the next requirement). The charm SHALL NOT apply the CA bundle in another reconciliation.

#### Scenario: A CA bundle with CRLF line ends
- **WHEN** the charm applied a CA bundle whose lines end with CRLF, and the next hook reads the same bundle
- **THEN** the charm does not run `update-ca-certificates` and pushes nothing

#### Scenario: The service cannot be planned yet
- **WHEN** a provider sends a certificate and hydra-sso did not publish its admin endpoint
- **THEN** the charm does not write its copy and pushes nothing
- **AND** the unit is Waiting with `Waiting for hydra-sso's endpoints`

### Requirement: The steps of an update of the CA bundle
To update the CA bundle, the charm SHALL do these steps:

1. Write the CA bundle to the copy. When the CA bundle is empty, the charm deletes the copy.
2. Run `update-ca-certificates --fresh --etccertsdir /tmp --localcertsdir /tmp/charm` in the charm container. The command builds `/tmp/ca-certificates.crt` from the system certificates and the copy.
3. Push `/tmp/ca-certificates.crt` to `/etc/ssl/certs/ca-certificates.crt` in the workload container, when the file there is different.

#### Scenario: The certificate authority is removed
- **WHEN** the operator removes the `receive-ca-cert` relation while the service runs
- **THEN** the charm deletes its copy and pushes a file without that certificate
- **AND** the charm restarts the service in the same hook

### Requirement: A changed CA bundle restarts the service
When step 3 of the update changed the file in the workload container, the charm SHALL restart the service in the plan of the same hook.

#### Scenario: A new certificate authority
- **WHEN** a provider sends a certificate in its application data over `receive-ca-cert` while the service runs
- **THEN** the charm pushes the new file to the workload container
- **AND** the charm restarts the service in the same hook

### Requirement: The charm tries a failed update again
When the update of the CA bundle fails, the charm SHALL write the error to its log and put its copy back as it was before the update. The charm SHALL NOT plan the service in that reconciliation. The next reconciliation then finds the same difference and does all the steps again. The charm sets no status for a failed update.

The update fails when `update-ca-certificates` exits with an error or cannot run, when Pebble refuses the push, or when Pebble does not answer in time.

#### Scenario: The push to the workload fails
- **WHEN** Pebble refuses the push of the new file
- **THEN** the charm puts its copy back as it was and does not plan the service
- **AND** the next reconciliation pushes the file again

#### Scenario: The removal of a certificate fails
- **WHEN** the CA bundle becomes empty and `update-ca-certificates` exits with an error
- **THEN** the charm writes the earlier CA bundle to its copy again
- **AND** the next reconciliation tries the removal again

### Requirement: A workload container that restarted gets the CA bundle again
When the workload container becomes ready, the charm SHALL delete its copy of the CA bundle before it reconciles. When the CA bundle is not empty, the reconciliation then finds a difference and applies the CA bundle again. A workload container that restarts alone loses the file that the charm pushed.

#### Scenario: The workload container restarts alone
- **WHEN** the workload container restarts and the charm container does not
- **THEN** the charm pushes the CA bundle to the workload container again

#### Scenario: A hook of another kind
- **WHEN** a `config-changed` hook runs and the CA bundle equals the copy of the charm
- **THEN** the charm pushes nothing
