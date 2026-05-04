import argparse
import yaml
from google.cloud import dataplex_v1
from google.protobuf import field_mask_pb2

def sync_metadata(hub_project, spoke_project, location, env):
    client = dataplex_v1.CatalogServiceClient()
    
    target_dataset = f"tpc_h_prod_iac_{env}"
    aspect_type_id = f"business-rule-v1-{env}"
    
    # The Aspect Type template lives in the HUB project
    aspect_type_path = f"projects/{hub_project}/locations/{location}/aspectTypes/{aspect_type_id}"
    aspect_map_key = f"{hub_project}.{location}.{aspect_type_id}"
    
    glossary_path = "../kc-app-governance/glossary.yaml"

    print(f"🚀 Starting Sync for [{env.upper()}] environment")

    try:
        with open(glossary_path, "r") as f:
            glossary = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"❌ Error: Could not find glossary.yaml at {glossary_path}")
        return

    for rule in glossary.get('business_rules', []):
        table_id = rule['target_table']
        
        # THE CRITICAL FIX: The entire Entry path must live in the SPOKE project
        entry_name = (
            f"projects/{spoke_project}/locations/{location}/entryGroups/@bigquery/entries/"
            f"bigquery.googleapis.com/projects/{spoke_project}/datasets/{target_dataset}/tables/{table_id}"
        )

        entry = dataplex_v1.Entry()
        entry.name = entry_name
        
        aspect = dataplex_v1.Aspect()
        aspect.aspect_type = aspect_type_path
        aspect.data = {"sql_formula": rule['sql_formula'], "status": rule['status']}
        
        entry.aspects[aspect_map_key] = aspect

        try:
            update_mask = field_mask_pb2.FieldMask(paths=["aspects"])
            client.update_entry(entry=entry, update_mask=update_mask)
            print(f"✅ Metadata Successfully Applied: {rule['name']} -> {table_id}")
        except Exception as e:
            print(f"⚠️ Error syncing {rule['name']}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", choices=["dev", "test", "prod"], required=True)
    parser.add_argument("--hub", default="jutomate-playground-hub")
    parser.add_argument("--spoke", default="jutomate-playground")
    args = parser.parse_args()
    sync_metadata(args.hub, args.spoke, "us-central1", args.env)